import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import User
from routes.auth import _token_secret, signup
from schemas.auth import SignupRequest
from schemas.organization import OrganizationCreate


def test_valid_organization():
    organization = OrganizationCreate(
        name="Apex Engineering Consultants",
        registration_number="REG-001",
        email="office@example.com",
    )
    assert organization.name == "Apex Engineering Consultants"


def test_organization_name_is_required():
    with pytest.raises(ValidationError):
        OrganizationCreate(name="A")


def test_organization_optional_fields_can_be_omitted():
    organization = OrganizationCreate(name="Civil Evaluator Engineering")
    assert organization.phone is None


def test_production_auth_requires_a_configured_token_secret(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("LOCAL_AUTH_SECRET", raising=False)
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="must be configured in production"):
        _token_secret()


def test_signup_cannot_take_over_a_legacy_account_by_email_alone():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine)()
    legacy_user = User(firebase_uid="legacy-firebase-uid", full_name="Legacy User", email="legacy@example.com")
    db.add(legacy_user)
    db.commit()
    try:
        payload = SignupRequest(
            full_name="Someone Else", email="legacy@example.com", password="new-password-123",
            organization_name="Untrusted Organization",
        )
        with pytest.raises(HTTPException) as error:
            signup(payload, db)
        assert error.value.status_code == 409
        db.refresh(legacy_user)
        assert legacy_user.full_name == "Legacy User"
        assert legacy_user.hashed_password is None
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
