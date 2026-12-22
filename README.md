# Agentic AI Hospital Management System

Safety-first agentic workflow foundation for clinician review. The backend coordinates four bounded roles: Archivist, Guardian, Scribe, and Orchestrator. A React + TypeScript + Material UI frontend provides a clinician review workspace.

## Current integration profile
No hospital EHR, licensed drug-interaction provider, or workforce identity provider has been selected. Local development therefore uses a synthetic patient fixture and two local demo clinician tokens. Real FHIR R4, licensed DDI, and OIDC integration points remain configurable. No real patient data is bundled.

## Backend
- FastAPI API with request/response validation.
- Read-only HL7 FHIR R4 adapter and local synthetic fixture adapter.
- Provenance references and incomplete/paginated retrieval detection.
- Deterministic Guardian checks; missing or incomplete evidence remains UNKNOWN.
- Strict adapter boundary for a licensed DDI provider.
- Scribe review draft; Orchestrator workflow and pending clinician approval.
- Optional deterministic CrewAI Flow mode and LLM-powered bounded CrewAI agents using local Ollama; Python remains the clinical safety authority.
- Local-only two-clinician demo authentication and production OIDC RS256/JWKS integration.
- Maker-checker approval rule and SQLAlchemy persistence for reviews/audit events.

## Frontend
The React application carries forward the UI foundation from the original Prescription-Guide-Agentic-AI-RAG-UI repository. Legacy patient registration/search and prescription-analysis pages were not copied because their /store, /patients, and /analyze endpoints do not exist in this backend.

The adapted UI:
- Reads GET /health and displays configuration readiness.
- Creates reviews through POST /v1/reviews.
- Displays evidence summary, safety checks, and Scribe draft.
- Records an independent clinician decision through POST /v1/reviews/{review_id}/decision.
- Sends bearer authentication tokens with protected API requests.

## Agent execution modes
Set `AGENT_EXECUTION_MODE=python` (default), `crewai_flow`, or `crewai_ollama` in `.env`.

For LLM-powered bounded agents, install Ollama locally, run `ollama pull qwen3:8b`, and set `AGENT_EXECUTION_MODE=crewai_ollama`. CrewAI connects to Ollama's local OpenAI-compatible endpoint. The Archivist, Guardian, Scribe, and Orchestrator use LLMs for evidence summarization, explanation, drafting, and bounded coordination. FHIR retrieval and safety classifications remain Python tools; the LLM cannot change PASS/FLAG/UNKNOWN results, write to the EHR, prescribe, or approve a review. See [docs/WORKFLOWS.md](docs/WORKFLOWS.md).

Ollama model choice is configurable through `OLLAMA_MODEL`; the default `qwen3:8b` is a general-purpose local model with tool-calling support, not a clinically validated model. Use synthetic data only until the model, prompts, tool use, privacy controls, and outputs have been evaluated and approved.

## Clinical and security limitations
This is an engineering prototype, not a validated medical device or production clinical decision support system. The synthetic fixture is not real clinical data. The FHIR adapter has not been tested against a hospital implementation. The DDI adapter is an integration contract, not a built-in interaction database; until a licensed provider is selected and configured, DDI status remains UNKNOWN. Exact coded allergy matching does not replace allergy reconciliation.

Never interpret UNKNOWN as safe. LLMs are not used to determine safety. The system does not prescribe, change orders, or write back to an EHR. A licensed clinician must review the draft and make the final recorded decision.

## Quick start

### Backend
1. Use Python 3.11+ and create a virtual environment.
2. Install dependencies: pip install -r requirements.txt
3. Copy .env.example to .env.
4. Generate two different tokens with python -c "import secrets; print(secrets.token_urlsafe(48))" (run twice) and set DEV_CLINICIAN_TOKEN_A and DEV_CLINICIAN_TOKEN_B.
5. Start: uvicorn backend.app.main:app --reload
6. API docs: http://127.0.0.1:8000/docs

### Frontend
In a second terminal, from the repository root:

    npm install
    npm run dev

Open http://localhost:5173. Set VITE_API_BASE_URL if the API is not running at http://localhost:8000.

### Local review flow
Use only patient ID synthetic-patient-001 in local synthetic mode. Authenticate with clinician A's token to create a review. Use clinician B's token and a reason of at least 10 characters to approve/reject it. The same clinician cannot approve their own review.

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

Proposed medications, if provided, must be confirmed RxNorm URNs in the form urn:rxnorm:{RxCUI}; free-text medication names are rejected.

## Workflow sequence

API -> Python FHIR retrieval -> Python deterministic Guardian checks -> LLM-assisted summaries/draft (when enabled) -> pending clinician approval -> independent clinician decision.

See [docs/WORKFLOWS.md](docs/WORKFLOWS.md), [docs/ADAPTERS_AND_APPROVAL.md](docs/ADAPTERS_AND_APPROVAL.md), [docs/LOCAL_DEVELOPMENT.md](docs/LOCAL_DEVELOPMENT.md), and [docs/FRONTEND.md](docs/FRONTEND.md).

## Production readiness work still required
- Select a hospital FHIR R4 endpoint and implement SMART/OAuth token lifecycle, scopes, consent, patient-level authorization, pagination, and vendor-specific conformance tests.
- Select a licensed DDI source, map its API schema, validate coverage and severity semantics, and obtain clinical governance approval.
- Select a workforce identity provider and configure OIDC, MFA, role mapping, and patient-level authorization.
- Add database migrations, encryption, backup/restore, immutable external audit export, rate limiting, monitoring, retention, and incident response.
- Conduct clinical validation, usability testing, privacy/security assessment, and regulatory review before any patient-care use.

## Security
Never commit tokens, real patient data, or secrets. SQLite is for local synthetic-data development only. Use a managed encrypted database and a secrets manager in deployed environments.
