# Frontend integration

## Origin and adaptation
The UI shell, React/Vite/TypeScript setup, Material UI theme, header/footer pattern, and API client approach are carried forward from Prescription-Guide-Agentic-AI-RAG-UI.

The source repository's patient registration, patient search, patient list, and prescription-analysis pages were intentionally not copied as-is. They depend on legacy backend routes (/store, /patient-details, /patients, /analyze/{id}) and an in-memory patient model. The current backend exposes a clinician-review API instead.

## Current API mapping
- Service readiness: GET /health (unauthenticated).
- Create review: POST /v1/reviews.
- Display: review status, evidence summary, safety checks, and Scribe draft.
- Independent clinician decision: POST /v1/reviews/{review_id}/decision.

All authenticated requests include Authorization: Bearer <token>. In local development, use one of the two configured demo tokens. The creator's token cannot approve their own review; use the second clinician token.

## Local setup
1. Start the backend as documented in the root README.
2. From the repository root run npm install.
3. Run npm run dev and open http://localhost:5173.
4. If the backend URL differs, set VITE_API_BASE_URL before starting/building the frontend.

## Medication input
The backend currently accepts only explicit RxNorm identifiers in the form urn:rxnorm:{RxCUI}. The UI therefore labels this field accordingly and does not provide a free-text drug-name field. No drug interaction service is selected, so DDI results remain UNKNOWN.

## Deliberate limitations
- This is a local development UI, not a production identity-management interface.
- Tokens are entered into the UI for local demonstration only; do not use this pattern as production credential storage.
- No patient registration, EHR write-back, prescription creation, or dispensing workflow is exposed.
- The health endpoint reports configuration readiness, not live provider validation.
- An UNKNOWN safety check must never be interpreted as PASS or as evidence of safety.
