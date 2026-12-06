from dataclasses import dataclass
from functools import lru_cache
from uuid import UUID
import jwt
from jwt import PyJWKClient
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from .config import get_settings
bearer = HTTPBearer(auto_error=False)
@dataclass(frozen=True)
class Principal:
    user_id: UUID
    email: str | None
@lru_cache
def jwks_client(url: str) -> PyJWKClient:
    return PyJWKClient(url, cache_keys=True, lifespan=300, timeout=5)
def require_principal(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Principal:
    settings = get_settings()
    if not settings.auth_configured:
        raise HTTPException(status_code=503, detail="Authentication is not configured")
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Bearer token required", headers={"WWW-Authenticate":"Bearer"})
    try:
        token = credentials.credentials
        key = jwks_client(settings.auth_jwks_url).get_signing_key_from_jwt(token)
        claims = jwt.decode(token, key.key, algorithms=["RS256", "ES256"], audience=settings.auth_audience,
            issuer=settings.auth_issuer, options={"require":["exp","iat","sub","iss","aud"]}, leeway=30)
        return Principal(UUID(claims["sub"]), claims.get("email") if isinstance(claims.get("email"), str) else None)
    except (jwt.PyJWTError, ValueError, KeyError):
        raise HTTPException(status_code=401, detail="Invalid or expired access token", headers={"WWW-Authenticate":"Bearer"})
