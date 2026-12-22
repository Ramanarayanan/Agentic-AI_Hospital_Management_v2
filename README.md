# Agentic AI Hospital Management System

Safety-first agentic workflow foundation for clinical review. The application coordinates four bounded roles: Archivist, Guardian, Scribe, and Orchestrator.

## Implemented
- FastAPI API with request/response validation.
- Read-only HL7 FHIR R4 adapter for Patient, AllergyIntolerance, MedicationRequest, MedicationStatement, Condition, and Observation.
- Provenance references and incomplete/paginated retrieval detection.
- Deterministic Guardian checks; missing or incomplete evidence remains UNKNOWN.
- Strict adapter boundary for a licensed drug-drug interaction (DDI) knowledge provider.
- Scribe review draft that does not diagnose or recommend treatment.
- Orchestrator workflow and pending clinician approval state.
- OIDC RS256/JWKS clinician authentication and APPROVED/REJECTED decision endpoint.
- SQLAlchemy persistence for review records and audit events.

## Important clinical limitation
This is an engineering integration baseline, not a validated medical device or production clinical decision support system. No hospital EHR, identity provider, or licensed DDI provider credentials are included. The FHIR adapter is standards-based but has not been tested against your hospital's implementation. The DDI adapter is a strict provider contract, not a built-in interaction database. It returns UNKNOWN until a real provider is configured and its response is verified. Exact coded allergy matching is deliberately conservative and does not replace allergy reconciliation.

Never interpret UNKNOWN as safe. LLMs are not used to determine safety. The system does not prescribe, change orders, or write back to the EHR. A licensed clinician must review the draft and make the final recorded decision.

## Quick start
1. Use Python 3.11+ and create a virtual environment.
2. Install dependencies: pip install -r requirements.txt
3. Copy .env.example to .env.
4. Configure a test FHIR R4 server, licensed DDI provider, and OIDC identity provider before calling workflow endpoints.
5. Run: uvicorn backend.app.main:app --reload
6. Open http://127.0.0.1:8000/docs.
7. Run tests: pytest -q.

Use synthetic patient data only during development. The workflow endpoints return HTTP 503 until clinician OIDC settings are configured.

## API
- GET /health — configuration readiness only; does not test credentials or clinical source validity.
- POST /v1/reviews — authenticated clinician creates a review.
- GET /v1/reviews/{review_id} — authenticated clinician retrieves a review.
- POST /v1/reviews/{review_id}/decision — authenticated clinician records APPROVED or REJECTED with a reason.

Example request:

    {
      "patient_id": "synthetic-patient-123",
      "clinical_question": "Review the reconciled medication list for this encounter.",
      "proposed_medications": ["urn:rxnorm:1049502"]
    }

Proposed medications must be confirmed RxNorm concept identifiers in the form urn:rxnorm:{RxCUI}. Free-text medication names are not automatically mapped.

## Agent sequence
API -> Orchestrator -> Archivist (FHIR) -> Guardian (deterministic checks + DDI provider) -> Scribe -> PENDING_CLINICIAN_APPROVAL -> authenticated clinician decision

See docs/WORKFLOWS.md and docs/ADAPTERS_AND_APPROVAL.md.

## Production readiness work still required
- Connect and contract-test the specific hospital FHIR server; implement SMART Backend Services/OAuth token acquisition and refresh, consent, patient-level authorization, and vendor pagination.
- Select a licensed DDI source, map its API schema, validate coverage and severity semantics, and obtain clinical governance approval.
- Add terminology mapping/reconciliation with user confirmation; current coded allergy comparison only detects exact RxNorm code matches.
- Add MFA policy, database migrations, encryption, backup/restore, immutable external audit export, rate limiting, monitoring, retention, and incident response. The API enforces a basic maker-checker rule: a different clinician must make the final decision.
- Conduct clinical validation, usability testing, privacy/security assessment, and regulatory review before any patient-care use.

## Security
Never commit tokens, real patient data, or secrets. SQLite is for local synthetic-data development only. Use a managed encrypted database and a secrets manager in deployed environments.
