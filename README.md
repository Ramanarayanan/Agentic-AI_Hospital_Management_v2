# Agentic AI Hospital Management System

A safety-first Agentic AI starter for clinical workflow support. This repository is a new implementation scaffold, not a continuation of the old UI codebase.

## Scope
- FastAPI service with typed request/response contracts.
- Privacy minimisation before any model-facing workflow.
- Explicit patient-context and drug-knowledge tool boundaries.
- Deterministic safety gates that fail closed when evidence is unavailable.
- Optional CrewAI orchestration, disabled by default.
- Mandatory clinician review; no autonomous prescribing or treatment decisions.

## Important clinical limitation
This is a software engineering prototype, not a medical device or clinical decision system. The included patient-history and drug-knowledge adapters are placeholders. They do not connect to an EHR, formulary, drug-label database, interaction database, or allergy service. Therefore, clinical checks return `UNKNOWN` unless a verified source is integrated. Never interpret an `UNKNOWN` result as safe.

## Quick start
1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and configure only non-production test credentials.
4. Start the API: `uvicorn backend.app.main:app --reload`
5. Open `http://127.0.0.1:8000/docs`
6. Run tests: `pytest -q`

## API
- `GET /health`
- `POST /v1/reviews` — submit a clinical review request.
- `GET /v1/reviews/{review_id}` — retrieve the in-memory review result.

## Architecture
`API -> validation -> privacy minimisation -> context/knowledge adapters -> deterministic safety gates -> optional agent summarisation -> clinician approval queue`

The initial storage is in-memory for local development only. Replace it with an access-controlled database before any pilot. Add authentication, authorisation, encryption, audit logging, retention controls, monitoring, and formal clinical validation before handling real patient data.

## Configuration
See `.env.example`. Agent execution is opt-in and should remain disabled until model governance, privacy, evaluation, and operational controls are in place.

## Development principles
- Evidence before conclusions.
- Unknown means unknown; do not infer a negative result.
- LLMs may summarise evidence, but must not override deterministic safety gates.
- Human clinician approval is mandatory.
- Do not place patient-identifiable information in logs, prompts, issue trackers, or test fixtures.
