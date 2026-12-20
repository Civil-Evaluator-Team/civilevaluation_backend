import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models.user import User
from routes import auth as auth_routes


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_firebase_token_creates_local_user(monkeypatch, db_session):
    monkeypatch.setattr(
        auth_routes,
        "verify_firebase_id_token",
        lambda token: {
            "uid": "firebase-user-123",
            "email": "ENGINEER@example.com",
            "email_verified": True,
            "name": "Test Engineer",
        },
    )
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="test-token")

    user = auth_routes.get_current_user(credentials=credentials, db=db_session)

    assert user.firebase_uid == "firebase-user-123"
    assert user.email == "engineer@example.com"
    assert user.full_name == "Test Engineer"
    assert user.hashed_password is None


def test_unverified_firebase_email_is_rejected(monkeypatch, db_session):
    monkeypatch.setattr(
        auth_routes,
        "verify_firebase_id_token",
        lambda token: {"uid": "firebase-user-456", "email": "pending@example.com", "email_verified": False},
    )
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="test-token")

    with pytest.raises(HTTPException) as error:
        auth_routes.get_current_user(credentials=credentials, db=db_session)

    assert error.value.status_code == 403
    assert db_session.query(User).count() == 0


def test_verified_firebase_email_links_existing_profile(monkeypatch, db_session):
    legacy_user = User(
        full_name="Existing Engineer",
        email="legacy@example.com",
        hashed_password="legacy-hash",
    )
    db_session.add(legacy_user)
    db_session.commit()
    legacy_id = legacy_user.id
    monkeypatch.setattr(
        auth_routes,
        "verify_firebase_id_token",
        lambda token: {
            "uid": "firebase-legacy-uid",
            "email": "legacy@example.com",
            "email_verified": True,
            "name": "Existing Engineer",
        },
    )
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="test-token")

    linked_user = auth_routes.get_current_user(credentials=credentials, db=db_session)

    assert linked_user.id == legacy_id
    assert linked_user.firebase_uid == "firebase-legacy-uid"
    assert db_session.query(User).count() == 1


def test_missing_bearer_token_is_rejected(db_session):
    with pytest.raises(HTTPException) as error:
        auth_routes.get_current_user(credentials=None, db=db_session)

    assert error.value.status_code == 401