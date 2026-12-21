import base64
import hashlib
import hmac
import json
import os
import secrets
import time

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from database.database import get_db
from models.user import User
from models.organization import Organization, OrganizationMember
from schemas.auth import (
    UserProfileResponse, UserProfileUpdate, SignupRequest, LoginRequest,
    LocalAuthResponse,
)

router = APIRouter()
bearer_scheme = HTTPBearer(auto_error=False)
TOKEN_TTL_SECONDS = 60 * 60 * 24 * 7


def _password_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return "scrypt$" + base64.urlsafe_b64encode(salt).decode() + "$" + base64.urlsafe_b64encode(derived).decode()


def _verify_password(password: str, stored: str | None) -> bool:
    if not stored or not stored.startswith("scrypt$"):
        return False
    try:
        _, salt_text, hash_text = stored.split("$", 2)
        salt = base64.urlsafe_b64decode(salt_text.encode())
        expected = base64.urlsafe_b64decode(hash_text.encode())
        actual = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def _token_secret() -> bytes:
    secret = os.getenv("LOCAL_AUTH_SECRET") or os.getenv("SECRET_KEY", "")
    if not secret:
        if os.getenv("APP_ENV", "development").strip().lower() in {"production", "prod"}:
            raise RuntimeError("LOCAL_AUTH_SECRET or SECRET_KEY must be configured in production")
        # Predictable fallback is restricted to local development and tests.
        secret = "civil-evaluator-local-testing-secret-change-before-deployment"
    return secret.encode("utf-8")


def _issue_token(user_id: int) -> str:
    payload = base64.urlsafe_b64encode(json.dumps({
        "sub": user_id, "exp": int(time.time()) + TOKEN_TTL_SECONDS
    }, separators=(",", ":")).encode()).decode().rstrip("=")
    signature = hmac.new(_token_secret(), payload.encode(), hashlib.sha256).digest()
    signed = base64.urlsafe_b64encode(signature).decode().rstrip("=")
    return payload + "." + signed


def _decode_token(token: str) -> int:
    try:
        payload, signature = token.split(".", 1)
        expected = base64.urlsafe_b64encode(
            hmac.new(_token_secret(), payload.encode(), hashlib.sha256).digest()
        ).decode().rstrip("=")
        if not hmac.compare_digest(signature, expected):
            raise ValueError("signature")
        decoded = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        if int(decoded["exp"]) < int(time.time()):
            raise ValueError("expired")
        return int(decoded["sub"])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired local session")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="A local access token is required")
    user_id = _decode_token(credentials.credentials)
    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User account is unavailable")
    return user


@router.post("/signup", response_model=LocalAuthResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if user is not None:
        # An email address alone does not prove ownership of a legacy profile.
        # Do not allow signup to take over an existing Firebase/local account.
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists or requires secure legacy-account migration",
        )
    user = User(full_name=payload.full_name.strip(), email=email, is_active=True)
    db.add(user)
    db.flush()
    user.hashed_password = _password_hash(payload.password)

    membership = db.query(OrganizationMember).filter_by(user_id=user.id, status="active").first()
    if membership:
        organization = db.query(Organization).filter_by(id=membership.organization_id).first()
    else:
        organization = Organization(name=payload.organization_name.strip())
        db.add(organization)
        db.flush()
        membership = OrganizationMember(organization_id=organization.id, user_id=user.id, role="owner", status="active")
        db.add(membership)

    db.commit()
    db.refresh(user)
    db.refresh(organization)
    return {
        "access_token": _issue_token(user.id),
        "token_type": "bearer",
        "user": user,
        "organization": {"id": organization.id, "name": organization.name, "role": membership.role},
    }


@router.post("/login", response_model=LocalAuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if user is None or not _verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="This account is disabled")
    membership = db.query(OrganizationMember).filter_by(user_id=user.id, status="active").first()
    organization = db.query(Organization).filter_by(id=membership.organization_id).first() if membership else None
    if organization is None:
        raise HTTPException(status_code=403, detail="No active organization is linked to this account")
    return {
        "access_token": _issue_token(user.id),
        "token_type": "bearer",
        "user": user,
        "organization": {"id": organization.id, "name": organization.name, "role": membership.role},
    }


@router.get("/me", response_model=UserProfileResponse)
def read_current_user(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserProfileResponse)
def update_current_user_profile(
    payload: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user
