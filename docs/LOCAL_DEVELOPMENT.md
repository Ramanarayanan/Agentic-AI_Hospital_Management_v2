# Local development without hospital integrations

No EHR, DDI provider, or identity provider has been selected. The repository supports a local workflow demonstration using synthetic data and development-only identities.

## Configure
Copy .env.example to .env. Keep APP_ENV=development, FHIR_MODE=synthetic, and AUTH_MODE=development. Generate two different long random tokens and set DEV_CLINICIAN_TOKEN_A and DEV_CLINICIAN_TOKEN_B. For example, run this twice:

    python -c "import secrets; print(secrets.token_urlsafe(48))"

Do not reuse tokens from this example, commit .env, or use development authentication outside a local machine. The application refuses to start if synthetic FHIR mode or development authentication is configured while APP_ENV is not development.

## Run
    python -m venv .venv
    # Windows PowerShell: .venv\Scripts\Activate.ps1
    # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn backend.app.main:app --reload

Open http://127.0.0.1:8000/docs. GET /health reports selected modes and whether settings are present; it does not validate a live external service.

## Create a synthetic review
Use patient id synthetic-patient-001 and test-only content. Send Authorization: Bearer {DEV_CLINICIAN_TOKEN_A} to POST /v1/reviews.

    {
      "patient_id": "synthetic-patient-001",
      "clinical_question": "Demonstrate the clinical review workflow using synthetic data.",
      "proposed_medications": []
    }

The review is stored as PENDING_CLINICIAN_APPROVAL. Because no DDI provider is configured, interaction status is UNKNOWN. The fixture contains an un-coded allergy history, so coded allergy matching is also UNKNOWN. The synthetic context's complete flag means only that its fixed fixture was read successfully; it does not imply a complete clinical record.

## Maker-checker approval
Use the review id returned by POST /v1/reviews. Send POST /v1/reviews/{review_id}/decision with:

    {
      "decision": "REJECTED",
      "reason": "Demonstration only; no production clinical data sources are configured."
    }

Authenticate this decision using DEV_CLINICIAN_TOKEN_B. Attempting the decision using token A is rejected because the review creator cannot approve their own review. This workflow demonstration is not a medical authorization or treatment order.

## Transition to real integrations
- EHR: select a FHIR R4 vendor/endpoint, obtain a sandbox tenant, review its CapabilityStatement, implement SMART/OAuth token lifecycle and vendor-specific contract tests, then set FHIR_MODE=fhir.
- DDI: select a licensed provider, obtain sandbox credentials, implement its exact API contract and terminology mapping, and add contract tests. Until then, DDI stays UNKNOWN.
- Identity: select the workforce identity provider, configure OIDC issuer, audience, JWKS URI and role claim, set AUTH_MODE=oidc, and disable development credentials. Before production, use APP_ENV=production and FHIR_MODE=fhir.
