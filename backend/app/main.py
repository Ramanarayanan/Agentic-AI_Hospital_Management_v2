from uuid import uuid4, UUID
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .schemas import ReviewRequest, ReviewResponse
from .privacy import minimise
from .knowledge import PatientContextAdapter, DrugKnowledgeAdapter
from .safety import evaluate_safety

app = FastAPI(title="Agentic AI Hospital Management API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)

_reviews: dict[UUID, ReviewResponse] = {}
patient_context = PatientContextAdapter()
drug_knowledge = DrugKnowledgeAdapter()

@app.get("/health")
def health():
    return {"status": "ok", "environment": settings.app_env}

@app.post("/v1/reviews", response_model=ReviewResponse)
def create_review(request: ReviewRequest):
    safe_input = minimise(request)
    patient_result = patient_context.retrieve(safe_input.patient_token)
    drug_result = drug_knowledge.retrieve(safe_input.medication_names)

    checks = evaluate_safety(patient_result.available, drug_result.available)
    evidence = "\n".join([
        f"Patient context: {patient_result.reason}",
        f"Drug knowledge: {drug_result.reason}",
        "No verified clinical evidence was retrieved.",
    ])

    agent_summary = None
    if settings.enable_llm_agent:
        from .agents import summarise_with_agent
        agent_summary = summarise_with_agent(safe_input.clinical_question, evidence)

    result = ReviewResponse(
        review_id=uuid4(),
        status="PENDING_CLINICIAN_APPROVAL",
        clinical_review_required=True,
        safety_checks=checks,
        evidence_summary=evidence,
        agent_summary=agent_summary,
    )
    _reviews[result.review_id] = result
    return result

@app.get("/v1/reviews/{review_id}", response_model=ReviewResponse)
def get_review(review_id: UUID):
    result = _reviews.get(review_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return result
