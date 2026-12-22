# Architecture

## Request lifecycle
1. FastAPI validates payload shape and size.
2. Privacy minimisation creates a tokenised patient reference and redacts a small set of obvious identifiers from free text.
3. Patient-context and drug-knowledge adapters are queried independently.
4. Deterministic safety gates emit PASS/FLAG/UNKNOWN. Current adapters are placeholders, so results remain UNKNOWN.
5. Optional CrewAI summarisation may describe supplied evidence; it cannot alter safety-check results.
6. API returns a review record requiring clinician approval.

## Agent roles (target architecture)
- **Archivist:** retrieve relevant, access-controlled patient history with provenance.
- **Guardian:** enforce allergy, interaction, contraindication, evidence freshness, and policy gates. Deterministic checks remain authoritative.
- **Scribe:** produce a concise, traceable summary for clinician review.
- **Orchestrator:** route work and enforce state transitions; it cannot bypass Guardian or clinician approval.

## Production replacements
Implement EHR and drug-data adapters with authentication, least privilege, source versioning, provenance, timeouts, retries, audit events, and contract tests. Add durable database storage, RBAC, secrets management, encryption, monitoring, retention policies, and a validated evaluation suite.
