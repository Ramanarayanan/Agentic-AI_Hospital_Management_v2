# FHIR, drug knowledge, and clinician approval integration

## FHIR R4 patient adapter
The read-only adapter calls Patient/{id}, then searches AllergyIntolerance, active MedicationRequest, active MedicationStatement, Condition, and Observation. It validates FHIR resource types and patient identity. It detects pagination and failed resource queries; incomplete context is surfaced as UNKNOWN. Configure a hospital-approved FHIR R4 base URL and least-privilege bearer token.

FHIR server support, scopes, patient identifiers, pagination, terminology bindings, and consent rules vary by vendor. Validate against the target hospital's CapabilityStatement and vendor implementation guide before integration testing.

## Drug-interaction knowledge adapter
The DDI adapter is a strict integration boundary. It requires a licensed clinical DDI service URL, credential, source name, and source version. Its response must contain status PASS or FLAG, a findings array, and complete=true before a PASS/FLAG is accepted. Transport errors, malformed responses, missing medication codes, or incomplete responses become UNKNOWN.

RxNorm provides drug terminology and normalization, not a complete interaction checker. NLM discontinued RxNav's drug-drug interaction feature on 2024-01-02. Do not use RxNorm name matching as proof that a drug combination is safe. Connect a licensed interaction provider and validate coverage, severity rules, update cadence, and clinical governance.

The API accepts proposed medication concepts only in the explicit form urn:rxnorm:{RxCUI}. Do not pass free-text names to the DDI endpoint and assume they have been correctly mapped. Add terminology mapping and human confirmation before clinical use.

## Clinician approval
All workflow endpoints require an OIDC JWT signed by the configured RS256 JWKS provider, with expected issuer, audience, expiry, subject, and configured clinician role. The decision endpoint accepts APPROVED or REJECTED plus a reason. Only PENDING_CLINICIAN_APPROVAL records can transition. Actor, action, timestamp, and reason are stored in an audit table.

This is an integration baseline, not hospital security certification. Configure MFA, workforce lifecycle, least privilege, patient-level authorization/consent checks, immutable external audit export, database encryption, backups, retention/deletion policies, and alerting before a pilot.

## Local development
Use synthetic data only. SQLite is for local development; use a managed encrypted database with migrations, backups, and access controls in a deployed environment.
