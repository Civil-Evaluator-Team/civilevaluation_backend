
from services.auth_service import (
    hash_password,
    verify_password
)


def test_password_hashing():

    password = "SecurePass123"

    hashed = hash_password(password)

    assert hashed != password


def test_password_verification():

    password = "SecurePass123"

    hashed = hash_password(password)

    assert verify_password(password, hashed)


def test_wrong_password():

    password = "SecurePass123"

    hashed = hash_password(password)

    assert not verify_password(
        "WrongPassword123",
        hashed
    )
