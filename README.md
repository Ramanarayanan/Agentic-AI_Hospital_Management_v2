# Agentic AI Hospital Management System

Safety-first agentic workflow foundation for clinical review. The application coordinates four bounded roles: Archivist, Guardian, Scribe, and Orchestrator.

## Current integration profile
No hospital EHR, licensed drug-interaction provider, or workforce identity provider has been selected. The repository therefore includes a local synthetic-data mode for development, while keeping real FHIR, licensed DDI, and OIDC integration points configurable. No real patient data is bundled.

## Implemented
- FastAPI API with request/response validation.
- Read-only HL7 FHIR R4 adapter for Patient, AllergyIntolerance, MedicationRequest, MedicationStatement, Condition, and Observation.
- Local synthetic FHIR fixture adapter for repeatable development.
- Provenance references and incomplete/paginated retrieval detection.
- Deterministic Guardian checks; missing or incomplete evidence remains UNKNOWN.
- Strict adapter boundary for a licensed drug-drug interaction (DDI) provider.
- Scribe review draft that does not diagnose or recommend treatment.
- Orchestrator workflow and pending clinician approval state.
- Local-only two-clinician demo authentication and production OIDC RS256/JWKS integration.
- Maker-checker approval rule: the creator cannot approve their own review.
- SQLAlchemy persistence for review records and audit events.

## Clinical and security limitations
This is an engineering prototype, not a validated medical device or production clinical decision support system. The synthetic fixture is not real clinical data. The FHIR adapter has not been tested against a hospital implementation. The DDI adapter is an integration contract, not a built-in interaction database; until a licensed provider is selected and configured, DDI status remains UNKNOWN. Exact coded allergy matching does not replace allergy reconciliation.

Never interpret UNKNOWN as safe. LLMs are not used to determine safety. The system does not prescribe, change orders, or write back to an EHR. A licensed clinician must review the draft and make the final recorded decision.

## Quick start
1. Use Python 3.11+ and create a virtual environment.
2. Install dependencies: pip install -r requirements.txt
3. Copy .env.example to .env.
4. Replace both DEV_CLINICIAN_TOKEN values with different long random secrets. These tokens are for local demonstration only.
5. Run: uvicorn backend.app.main:app --reload
6. Open http://127.0.0.1:8000/docs.
7. Run tests: pytest -q.

Use only the patient id synthetic-patient-001 in local synthetic mode. Authenticate with either local demo token. Create a review using clinician A's token and approve/reject it using clinician B's token. The same clinician cannot approve their own review.

## API
- GET /health — configuration readiness only; does not test credentials or clinical source validity.
- POST /v1/reviews — authenticated clinician creates a review.
- GET /v1/reviews/{review_id} — authenticated clinician retrieves a review.
- POST /v1/reviews/{review_id}/decision — authenticated clinician records APPROVED or REJECTED with a reason.

Example request:

    {
      "patient_id": "synthetic-patient-001",
      "clinical_question": "Review the reconciled medication list for this encounter.",
      "proposed_medications": []
    }

## Agent sequence
API -> Orchestrator -> Archivist -> Guardian -> Scribe -> PENDING_CLINICIAN_APPROVAL -> independent clinician decision

See docs/WORKFLOWS.md, docs/ADAPTERS_AND_APPROVAL.md, and docs/LOCAL_DEVELOPMENT.md.

## Production readiness work still required
- Select a hospital FHIR R4 endpoint and implement its SMART/OAuth token lifecycle, scopes, consent, patient-level authorization, pagination, and vendor-specific conformance tests.
- Select a licensed DDI source, map its API schema, validate coverage and severity semantics, and obtain clinical governance approval.
- Select a workforce identity provider and configure OIDC, MFA, role mapping, and patient-level authorization. Development token auth is blocked outside development.
- Add database migrations, encryption, backup/restore, immutable external audit export, rate limiting, monitoring, retention, and incident response.
- Conduct clinical validation, usability testing, privacy/security assessment, and regulatory review before any patient-care use.

## Security
Never commit tokens, real patient data, or secrets. SQLite is for local synthetic-data development only. Use a managed encrypted database and a secrets manager in deployed environments.
