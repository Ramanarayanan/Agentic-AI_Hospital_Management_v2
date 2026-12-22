import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from backend.app.auth import require_clinician
from backend.app.config import settings

def credentials(token):
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

def test_local_tokens_map_to_two_distinct_clinician_identities(monkeypatch):
    monkeypatch.setattr(settings, "app_env", "development")
    monkeypatch.setattr(settings, "auth_mode", "development")
    monkeypatch.setattr(settings, "dev_clinician_token_a", "local-token-a")
    monkeypatch.setattr(settings, "dev_clinician_token_b", "local-token-b")
    assert require_clinician(credentials("local-token-a"))["sub"] == "demo-clinician-a"
    assert require_clinician(credentials("local-token-b"))["sub"] == "demo-clinician-b"

def test_local_auth_is_rejected_outside_development(monkeypatch):
    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "auth_mode", "development")
    monkeypatch.setattr(settings, "dev_clinician_token_a", "local-token-a")
    with pytest.raises(HTTPException) as exc:
        require_clinician(credentials("local-token-a"))
    assert exc.value.status_code == 503
