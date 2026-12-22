from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    cors_origins: str = "http://localhost:5173"
    database_url: str = "sqlite:///./hospital_management.db"

    # Deterministic Python is the default. CrewAI Flow is an optional execution engine.
    # python: deterministic Python orchestrator; crewai_flow: deterministic CrewAI Flow;
    # crewai_ollama: LLM-powered bounded CrewAI agents using local Ollama.
    agent_execution_mode: str = "python"
    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_model: str = "qwen3:8b"
    ollama_timeout_seconds: float = 120.0
    ollama_max_tokens: int = 2048

    # synthetic is permitted only for local development; production must use FHIR R4.
    fhir_mode: str = "synthetic"
    fhir_base_url: str | None = None
    fhir_bearer_token: str | None = None
    fhir_timeout_seconds: float = 10.0

    # No DDI provider is selected yet. Missing provider always means UNKNOWN.
    ddi_api_url: str | None = None
    ddi_api_token: str | None = None
    ddi_source_name: str | None = None
    ddi_source_version: str | None = None

    # Local demo identity is development-only. Production must use OIDC.
    auth_mode: str = "development"
    dev_clinician_token_a: str | None = None
    dev_clinician_token_b: str | None = None
    oidc_jwks_url: str | None = None
    oidc_issuer: str | None = None
    oidc_audience: str | None = None
    clinician_role_claim: str = "roles"
    clinician_role_value: str = "clinician"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

settings = Settings()
