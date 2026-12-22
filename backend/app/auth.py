import hmac
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from jwt import PyJWKClient
from .config import settings

bearer = HTTPBearer(auto_error=False)

def require_clinician(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required.")

    # Local-only demo identities. Disabled automatically outside APP_ENV=development.
    if settings.auth_mode == "development":
        if settings.app_env != "development":
            raise HTTPException(status_code=503, detail="Development authentication is forbidden outside development.")
        token = credentials.credentials
        if settings.dev_clinician_token_a and hmac.compare_digest(token, settings.dev_clinician_token_a):
            return {"sub": "demo-clinician-a", "roles": [settings.clinician_role_value], "auth_mode": "development"}
        if settings.dev_clinician_token_b and hmac.compare_digest(token, settings.dev_clinician_token_b):
            return {"sub": "demo-clinician-b", "roles": [settings.clinician_role_value], "auth_mode": "development"}
        raise HTTPException(status_code=401, detail="Invalid local demo clinician token.")

    if settings.auth_mode != "oidc" or not all([settings.oidc_jwks_url, settings.oidc_issuer, settings.oidc_audience]):
        raise HTTPException(status_code=503, detail="Clinician OIDC identity provider is not configured.")
    try:
        key = PyJWKClient(settings.oidc_jwks_url).get_signing_key_from_jwt(credentials.credentials)
        claims = jwt.decode(credentials.credentials, key.key, algorithms=["RS256"], issuer=settings.oidc_issuer, audience=settings.oidc_audience, options={"require": ["exp", "iat", "iss", "aud", "sub"]})
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid clinician identity token.")
    roles = claims.get(settings.clinician_role_claim, [])
    if isinstance(roles, str): roles = [roles]
    if settings.clinician_role_value not in roles:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Clinician role required.")
    return claims
