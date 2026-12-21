import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import User, Organization, OrganizationMember, Project, ProjectMember, Property, PropertyLocation, Building, BuildingFloor, Measurement, Calculation, RateAnalysis, Inspection, Observation, Document, ValuationRecord, ValuationItem, CostRecord, Sale, Report, ReportTemplate  # noqa: F401
from routes import auth as auth_routes
from schemas.auth import SignupRequest, LoginRequest


@pytest.fixture
def db_session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_signup_creates_local_user_and_organization(db_session):
    result = auth_routes.signup(
        SignupRequest(full_name="Test Engineer", email="ENGINEER@example.com", password="safe-password-123", organization_name="Test Engineering"),
        db_session,
    )
    user = db_session.query(User).filter_by(email="engineer@example.com").one()
    organization = db_session.query(Organization).filter_by(name="Test Engineering").one()
    membership = db_session.query(OrganizationMember).filter_by(user_id=user.id, organization_id=organization.id).one()

    assert result["access_token"]
    assert user.full_name == "Test Engineer"
    assert user.hashed_password != "safe-password-123"
    assert user.hashed_password.startswith("scrypt$")
    assert membership.role == "owner"


def test_login_issues_token_and_password_is_verified(db_session):
    auth_routes.signup(
        SignupRequest(full_name="Test Engineer", email="engineer@example.com", password="safe-password-123", organization_name="Test Engineering"),
        db_session,
    )
    result = auth_routes.login(LoginRequest(email="ENGINEER@example.com", password="safe-password-123"), db_session)
    assert result["access_token"]
    assert result["organization"]["name"] == "Test Engineering"


def test_login_rejects_wrong_password(db_session):
    auth_routes.signup(
        SignupRequest(full_name="Test Engineer", email="engineer@example.com", password="safe-password-123", organization_name="Test Engineering"),
        db_session,
    )
    with pytest.raises(HTTPException) as error:
        auth_routes.login(LoginRequest(email="engineer@example.com", password="incorrect"), db_session)
    assert error.value.status_code == 401


def test_local_bearer_token_resolves_user(db_session):
    result = auth_routes.signup(
        SignupRequest(full_name="Test Engineer", email="engineer@example.com", password="safe-password-123", organization_name="Test Engineering"),
        db_session,
    )
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=result["access_token"])
    user = auth_routes.get_current_user(credentials=credentials, db=db_session)
    assert user.email == "engineer@example.com"


def test_missing_bearer_token_is_rejected(db_session):
    with pytest.raises(HTTPException) as error:
        auth_routes.get_current_user(credentials=None, db=db_session)
    assert error.value.status_code == 401
