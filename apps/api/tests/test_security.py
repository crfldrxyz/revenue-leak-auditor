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

from pydantic import ValidationError
from app.schemas import OrganizationCreate


def test_organization_name_is_trimmed_before_validation():
    payload = OrganizationCreate(name="  Northstar  ")
    assert payload.name == "Northstar"


def test_blank_organization_name_is_rejected():
    with pytest.raises(ValidationError):
        OrganizationCreate(name="   ")


def test_currency_must_be_three_uppercase_letters():
    with pytest.raises(ValidationError):
        OrganizationCreate(name="Northstar", currency="usd")
