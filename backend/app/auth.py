from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from jwt import PyJWKClient
from .config import settings

bearer = HTTPBearer(auto_error=False)

def require_clinician(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    if not all([settings.oidc_jwks_url, settings.oidc_issuer, settings.oidc_audience]):
        raise HTTPException(status_code=503, detail="Clinician identity provider is not configured.")
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required.")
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
