from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from database.database import get_db
from models.user import User
from schemas.auth import UserProfileResponse, UserProfileUpdate
from services.firebase_service import verify_firebase_id_token

router = APIRouter()
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A Firebase ID token is required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    claims = verify_firebase_id_token(credentials.credentials)
    firebase_uid = claims.get("uid")
    email = (claims.get("email") or "").strip().lower()
    if not firebase_uid or not email:
        raise HTTPException(status_code=401, detail="Firebase account must have an email address")
    if not claims.get("email_verified", False):
        raise HTTPException(status_code=403, detail="Please verify your email address before using Civil Evaluator")

    user = db.query(User).filter(User.firebase_uid == firebase_uid).first()
    if user is None:
        # Firebase has already verified this email above, so an existing local
        # profile with the same verified email can be linked without losing its ID.
        email_owner = db.query(User).filter(User.email == email).first()
        if email_owner is not None:
            if email_owner.firebase_uid and email_owner.firebase_uid != firebase_uid:
                raise HTTPException(status_code=409, detail="This email is linked to a different Firebase account")
            user = email_owner
            user.firebase_uid = firebase_uid
        else:
            user = User(
                firebase_uid=firebase_uid,
                full_name=(claims.get("name") or email.split("@", 1)[0])[:150],
                email=email,
                phone=claims.get("phone_number"),
                photo_url=claims.get("picture"),
                is_active=True,
            )
            db.add(user)
        db.commit()
        db.refresh(user)

    if not user.is_active:
        raise HTTPException(status_code=403, detail="This account is disabled")

    # Keep application profile fields editable in Civil Evaluator. Firebase is
    # authoritative for identity and verified email, not for every profile edit.
    if user.email != email:
        user.email = email
        db.commit()
        db.refresh(user)
    return user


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