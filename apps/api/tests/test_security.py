from uuid import UUID
import pytest
from fastapi import HTTPException
from app.security import Principal, require_principal
def test_missing_auth_configuration_fails_closed(monkeypatch):
    monkeypatch.setenv("AUTH_JWKS_URL", "")
    monkeypatch.setenv("AUTH_ISSUER", "")
    with pytest.raises(HTTPException) as exc: require_principal(None)
    assert exc.value.status_code == 503
def test_principal_uses_uuid_subject():
    principal=Principal(UUID("00000000-0000-0000-0000-000000000001"),None)
    assert isinstance(principal.user_id,UUID)
