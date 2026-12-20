
from sqlalchemy import Boolean, Column, DateTime, Integer, String
from sqlalchemy.sql import func

from database.connection import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    firebase_uid = Column(String(128), unique=True, index=True, nullable=True)
    # Nullable only to support a safe migration of existing manually-created accounts.
    hashed_password = Column(String(255), nullable=True)
    phone = Column(String(40), nullable=True)
    photo_url = Column(String(2048), nullable=True)
    is_active = Column(Boolean, nullable=False, default=True, server_default="true")
    # Existing production rows include nullable timestamps; keep ORM metadata aligned.
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
