# FHIR, drug knowledge, and clinician approval integration

## Current selected state
No EHR, DDI provider, or identity provider has been selected. Local development therefore uses synthetic fixtures and two local demo identities. These modes are explicitly blocked outside APP_ENV=development.

## FHIR R4 patient adapter
The read-only adapter calls Patient/{id}, then searches AllergyIntolerance, active MedicationRequest, active MedicationStatement, Condition, and Observation. It validates FHIR resource types and patient identity. It detects pagination and failed resource queries; incomplete context is surfaced as UNKNOWN. It has not been tested against a named vendor. Before connection, obtain a sandbox, inspect its CapabilityStatement, verify search parameter support, implement SMART/OAuth token acquisition and refresh, and enforce scopes, consent, and patient-level authorization.

## Synthetic adapter
SyntheticFhirAdapter returns only synthetic-patient-001 and labels provenance as synthetic-fixture-v1. The fixture includes a synthetic Patient and an un-coded, unverified allergy-history entry. It does not represent a complete clinical chart and must never be used for patient care. Its complete flag means the fixture adapter returned its entire fixed fixture, not that the patient's clinical record is complete.

## Drug-interaction knowledge adapter
No provider has been selected. The DDI adapter therefore returns UNKNOWN. It requires a licensed service URL, credential, source name, and source version. Its response must contain status PASS or FLAG, a findings array, and complete=true before a result is accepted. Transport errors, malformed responses, missing medication codes, or incomplete responses become UNKNOWN.

RxNorm is a terminology system, not a complete interaction checker. Do not use RxNorm name matching as proof that a drug combination is safe. Select a licensed interaction provider and validate its coverage, severity semantics, update cadence, and clinical governance. Add explicit terminology mapping and human confirmation before clinical use.

## Clinician authentication and approval
Local development can use two different bearer tokens, mapped to demo-clinician-a and demo-clinician-b. This mode is accepted only when APP_ENV=development. Production must use OIDC JWT validation with RS256/JWKS, issuer, audience, expiry, subject, and a configured clinician role. The decision endpoint accepts APPROVED or REJECTED plus a reason. Only pending reviews can transition, and a different clinician must make the decision from the creator. Actor, action, timestamp, and reason are stored in an audit table.

This is not hospital security certification. Configure MFA, workforce lifecycle, least privilege, patient-level authorization/consent checks, immutable external audit export, database encryption, backups, retention/deletion policies, and alerting before a pilot.
