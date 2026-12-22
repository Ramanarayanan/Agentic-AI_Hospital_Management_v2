# Agent workflows

## Archivist
In real integration mode, reads Patient/{id} from a configured FHIR R4 endpoint and retrieves AllergyIntolerance, active MedicationRequest, active MedicationStatement, Condition, and recent Observation resources. It preserves source/resource identifiers and marks partial or paginated retrieval as incomplete. In local development, SyntheticFhirAdapter serves only synthetic-patient-001 and labels all provenance synthetic-fixture-v1.

## Guardian
Runs deterministic checks only. It checks exact coded allergy matches for explicitly supplied RxNorm concepts and calls the configured DDI provider. Missing or incomplete evidence always produces UNKNOWN. Synthetic fixture context is never marked clinically complete. With no selected DDI provider, interaction status is UNKNOWN. No LLM can change a safety status.

## Scribe
Creates a structured review draft containing retrieval counts, safety results, provenance context, and limitations. It does not diagnose, recommend a medication, or calculate a dose.

## Orchestrator
Runs Archivist -> Guardian -> Scribe -> PENDING_CLINICIAN_APPROVAL. It does not submit prescriptions or change the EHR. A separate authenticated clinician action records approval/rejection and audit details. The creator cannot make the final decision; a second clinician identity is required.

## Current no-vendor mode
No EHR, DDI provider, or workforce IdP has been selected. Local demo identity uses two independently configured tokens and is accepted only with APP_ENV=development. Production must use FHIR_MODE=fhir and AUTH_MODE=oidc. Development authentication and synthetic patient data are blocked outside development.
