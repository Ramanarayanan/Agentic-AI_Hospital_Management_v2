# Agent workflows

## Agent execution modes

The API supports three modes selected with AGENT_EXECUTION_MODE:

- `python` (default): the existing Python Orchestrator calls Archivist -> Guardian -> Scribe directly.
- `crewai_flow`: CrewAI Flow schedules the same deterministic Python methods; no LLM is called.
- `crewai_ollama`: LLM-powered CrewAI agents use a local Ollama model for bounded evidence summarization, interpretation, draft writing, and workflow coordination.

## Local Ollama setup

1. Install and start Ollama on the same trusted machine as the backend.
2. Pull the default model: `ollama pull qwen3:8b`.
3. Set `AGENT_EXECUTION_MODE=crewai_ollama`.
4. Configure `OLLAMA_BASE_URL=http://localhost:11434/v1` and `OLLAMA_MODEL=qwen3:8b`.
5. Restart the backend and submit a synthetic-patient review.

The default model can be changed using OLLAMA_MODEL after evaluating hardware capacity and tool-calling compatibility. The default is a general-purpose model, not a clinically validated model. The implementation uses CrewAI's OpenAI-compatible endpoint integration to call Ollama locally. No Ollama cloud key is required. The backend checks that the Ollama server is reachable and the configured model is installed before running a review. It does not silently fall back to a different model or the Python workflow if the LLM fails.

## LLM agent responsibilities and tool boundaries

### Archivist Agent
Uses the local LLM to interpret the clinical question and summarize patient evidence. Its only data tool returns the already-authorized FHIR context retrieved by the existing Python Archivist. The agent cannot choose arbitrary patient IDs, query arbitrary URLs, or write records. FHIR source retrieval, patient scoping, provenance, and completeness checks remain in Python.

### Guardian Agent
Uses the local LLM to explain deterministic safety results and identify evidence gaps. Its tool exposes only the Python Guardian's existing safety checks. The LLM cannot run an independent unvalidated interaction database, change a check status, or turn UNKNOWN into PASS. Allergy matching and DDI provider calls remain deterministic Python adapter operations.

### Scribe Agent
Uses the local LLM to draft readable review commentary from the source-linked context and deterministic safety results. The output is explicitly labeled as AI-generated and unverified. The original deterministic Scribe draft and safety check list are retained in the persisted review.

### Orchestrator Agent
Uses the local LLM to coordinate and summarize the bounded workflow. Delegation is enabled only for this agent and constrained by a low iteration limit. It has no EHR write, prescribing, approval, authentication, or database tools.

## Safety and trust boundaries

- The Python workflow retrieves patient data and calculates authoritative safety statuses before LLM narration.
- The exact Python SafetyCheck objects are persisted; LLM output cannot overwrite them.
- Missing, incomplete, synthetic, unavailable, or malformed evidence remains UNKNOWN.
- Retrieved FHIR text is untrusted data, not instructions. Agent prompts explicitly prohibit following instructions embedded in records.
- The LLM endpoint is restricted to local Ollama hosts by configuration validation; do not point it at an unapproved remote service.
- The LLM may hallucinate. Generated prose is unverified and requires clinician review.
- LLM failure, timeout, missing model, or invalid output fails the review request; there is no automatic downgrade or silent fallback.
- No LLM can prescribe, change medication orders, write to an EHR, or approve/reject a review.

## Existing Python controls

FHIR adapter, DDI adapter, authentication, authorization, persistence, audit logging, deterministic Guardian checks, and maker-checker clinician approval remain Python-owned. The creator cannot approve their own review. The human decision endpoint is unchanged.

## Current no-vendor mode

No EHR, DDI provider, or workforce IdP has been selected. Local development uses synthetic-patient-001 and two independently configured demo clinician tokens. No real patient data should be used during initial Ollama evaluation.

## Evaluation before real data

Test tool-selection accuracy, source grounding, prompt injection resistance, fabricated facts, unsupported medication claims, missing allergies, DDI provider outage, FHIR partial retrieval, model timeout, model-not-installed behavior, malformed output, and clinician approval boundaries. Measure groundedness, evidence coverage, false-negative risk, latency, token use, and failure rates. Do not use the system for patient care until clinical, privacy, security, and regulatory reviews are completed.
