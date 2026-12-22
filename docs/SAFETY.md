# Safety and privacy boundaries

- This project is a prototype and must not be used to make patient-care decisions.
- No real patient data should be submitted to the demo API.
- Regex-based redaction is incomplete and is not certified de-identification.
- Do not log request bodies, prompts, patient references, or model outputs containing sensitive data.
- The current knowledge adapters are deliberately unavailable; every clinical check must remain UNKNOWN.
- Never convert UNKNOWN into PASS or a negative finding.
- LLM output is non-authoritative and must not override deterministic checks.
- Clinician review and approval are mandatory.
- Before any real-world evaluation, obtain clinical, privacy, security, regulatory, and institutional review.
