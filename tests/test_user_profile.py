from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from models import User
from routes.auth import update_current_user_profile
from schemas.auth import UserProfileUpdate


def test_user_can_update_application_profile():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    user = User(firebase_uid="profile-test-uid", full_name="Original Name", email="profile@example.com")
    session.add(user)
    session.commit()
    try:
        updated = update_current_user_profile(
            UserProfileUpdate(full_name="Updated Name", phone="+9779800000000"),
            session,
            user,
        )
        assert updated.full_name == "Updated Name"
        assert updated.phone == "+9779800000000"
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()