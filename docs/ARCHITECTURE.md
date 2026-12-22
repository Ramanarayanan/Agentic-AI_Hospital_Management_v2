# Architecture

## Runtime workflow
FastAPI validates the request and requires a clinician OIDC JWT. The Orchestrator calls Archivist, Guardian, and Scribe in order. The review is persisted as PENDING_CLINICIAN_APPROVAL. A separate authenticated decision request records APPROVED or REJECTED and an audit event.

## Agents
- Archivist reads a patient and relevant clinical resources from a configured read-only FHIR R4 endpoint, retaining resource references and detecting incomplete retrieval.
- Guardian runs deterministic coded allergy matching and delegates drug-drug interaction evaluation to a configured licensed DDI provider. UNKNOWN is preserved when evidence is missing or incomplete.
- Scribe produces a factual review draft and limitations; it does not make treatment recommendations.
- Orchestrator enforces sequence and workflow state. It cannot write prescriptions or update EHR resources.

## Persistence and identity
SQLAlchemy persists review and audit records. OIDC JWT validation uses RS256 and the provider's JWKS, issuer, audience, expiry, subject, and configured clinician role.

## Boundaries
FHIR and DDI integration settings must be configured for the actual hospital/vendor. The DDI endpoint is a provider-specific contract, not a universal standard. Production deployment requires patient-level authorization/consent enforcement, SMART token lifecycle, maker-checker policy, encrypted database, migrations, immutable audit export, monitoring, and clinical validation.
