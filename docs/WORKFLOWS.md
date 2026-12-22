# Agent workflows

## Archivist
Reads a patient from FHIR R4 and retrieves allergies, active medication requests/statements, conditions, and recent observations. It preserves source/resource identifiers and marks partial or paginated retrieval as incomplete.

## Guardian
Runs deterministic checks only. It checks exact coded allergy matches for explicitly supplied RxNorm concepts and calls the configured DDI provider. Missing or incomplete data always produces UNKNOWN. No LLM can change a safety status.

## Scribe
Creates a structured review draft containing retrieval counts, safety results, and limitations. It does not recommend a medication or dose.

## Orchestrator
Runs Archivist -> Guardian -> Scribe -> pending clinician approval. It does not submit prescriptions or change the EHR. A separate authenticated clinician action records approval/rejection and audit details.
