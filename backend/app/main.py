from datetime import datetime, timezone
from uuid import uuid4, UUID
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .config import settings
from .schemas import ReviewRequest, ReviewResponse, ClinicianDecision, SafetyCheck
from .adapters import FhirR4Adapter, SyntheticFhirAdapter, DdiKnowledgeAdapter
from .agents import Archivist, Guardian, Scribe, Orchestrator
from .crewai_runner import CrewAIFlowRunner
from .crewai_ollama import CrewAILlmRunner
from .auth import require_clinician
from .repository import SessionLocal, ReviewRecord, record_event

if settings.agent_execution_mode not in {"python", "crewai_flow", "crewai_ollama"}:
    raise RuntimeError("AGENT_EXECUTION_MODE must be python, crewai_flow, or crewai_ollama.")
if settings.fhir_mode == "synthetic" and settings.app_env != "development":
    raise RuntimeError("Synthetic FHIR mode is permitted only in development.")
if settings.fhir_mode not in {"synthetic", "fhir"}:
    raise RuntimeError("FHIR_MODE must be 'synthetic' or 'fhir'.")
if settings.auth_mode == "development" and settings.app_env != "development":
    raise RuntimeError("Development authentication is forbidden outside development.")
if settings.app_env == "production":
    if settings.fhir_mode != "fhir" or not settings.fhir_base_url or not settings.fhir_bearer_token:
        raise RuntimeError("Production requires a configured hospital FHIR R4 endpoint and credential.")
    if settings.auth_mode != "oidc" or not all([settings.oidc_jwks_url, settings.oidc_issuer, settings.oidc_audience]):
        raise RuntimeError("Production requires a configured workforce OIDC identity provider.")
    if not all([settings.ddi_api_url, settings.ddi_api_token, settings.ddi_source_name, settings.ddi_source_version]):
        raise RuntimeError("Production requires an approved and configured licensed DDI provider.")
    if settings.database_url.startswith("sqlite"):
        raise RuntimeError("Production requires a managed database; SQLite is development-only.")

app = FastAPI(title="Agentic AI Hospital Management API", version="0.3.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type", "Authorization"])

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def get_fhir_adapter():
    if settings.fhir_mode == "synthetic":
        return SyntheticFhirAdapter()
    return FhirR4Adapter()

def serialize(record):
    return ReviewResponse(review_id=UUID(record.review_id), status=record.status, clinical_review_required=record.status == "PENDING_CLINICIAN_APPROVAL", safety_checks=[SafetyCheck.model_validate(x) for x in record.checks], evidence_summary=record.evidence_summary, scribe_note=record.scribe_note, created_at=record.created_at.isoformat(), decision_by=record.decision_by, decision_at=record.decision_at.isoformat() if record.decision_at else None, decision_reason=record.decision_reason)

@app.get("/health")
def health():
    return {"status": "ok", "environment": settings.app_env, "fhir_mode": settings.fhir_mode, "fhir_configured": settings.fhir_mode == "synthetic" or bool(settings.fhir_base_url and settings.fhir_bearer_token), "ddi_configured": bool(settings.ddi_api_url and settings.ddi_api_token and settings.ddi_source_name and settings.ddi_source_version), "auth_mode": settings.auth_mode, "agent_execution_mode": settings.agent_execution_mode, "ollama_configured": bool(settings.ollama_base_url and settings.ollama_model), "clinician_auth_configured": (settings.auth_mode == "development" and bool(settings.dev_clinician_token_a and settings.dev_clinician_token_b)) or (settings.auth_mode == "oidc" and bool(settings.oidc_jwks_url and settings.oidc_issuer and settings.oidc_audience))}

@app.post("/v1/reviews", response_model=ReviewResponse)
def create_review(request: ReviewRequest, claims: dict = Depends(require_clinician), db: Session = Depends(get_db)):
    archivist = Archivist(get_fhir_adapter())
    guardian = Guardian(DdiKnowledgeAdapter())
    scribe = Scribe()
    if settings.agent_execution_mode == "crewai_flow":
        workflow = CrewAIFlowRunner(archivist, guardian, scribe)
    elif settings.agent_execution_mode == "crewai_ollama":
        workflow = CrewAILlmRunner(archivist, guardian, scribe)
    else:
        workflow = Orchestrator(archivist, guardian, scribe)
    try:
        state, checks, summary, note, context = workflow.run(request.patient_id, request.clinical_question, request.proposed_medications)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Clinical data retrieval/workflow failed ({type(exc).__name__}).")
    review_id = str(uuid4())
    record = ReviewRecord(review_id=review_id, patient_id=request.patient_id, created_by=claims["sub"], status=state, checks=[x.model_dump() for x in checks], evidence_summary=summary, scribe_note=note)
    db.add(record)
    db.commit()
    record_event(db, review_id, claims["sub"], "REVIEW_CREATED")
    return serialize(record)

@app.get("/v1/reviews/{review_id}", response_model=ReviewResponse)
def get_review(review_id: UUID, claims: dict = Depends(require_clinician), db: Session = Depends(get_db)):
    record = db.get(ReviewRecord, str(review_id))
    if not record: raise HTTPException(status_code=404, detail="Review not found.")
    return serialize(record)

@app.post("/v1/reviews/{review_id}/decision", response_model=ReviewResponse)
def decide_review(review_id: UUID, decision: ClinicianDecision, claims: dict = Depends(require_clinician), db: Session = Depends(get_db)):
    record = db.get(ReviewRecord, str(review_id))
    if not record: raise HTTPException(status_code=404, detail="Review not found.")
    if record.status != "PENDING_CLINICIAN_APPROVAL":
        raise HTTPException(status_code=409, detail="Only pending reviews can receive a clinician decision.")
    if record.created_by == claims["sub"]:
        raise HTTPException(status_code=403, detail="A different clinician must approve or reject this review (maker-checker control).")
    record.status = decision.decision
    record.decision_by = claims["sub"]
    record.decision_at = datetime.now(timezone.utc)
    record.decision_reason = decision.reason
    db.commit()
    record_event(db, str(review_id), claims["sub"], decision.decision, decision.reason)
    return serialize(record)
