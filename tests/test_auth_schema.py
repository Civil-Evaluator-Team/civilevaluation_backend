import pytest
from pydantic import ValidationError
from schemas.auth import RegisterRequest


def test_valid_registration():

    user = RegisterRequest(
        full_name="Ayush Chaurasiya",
        email="ayush@example.com",
        password="password123",
        confirm_password="password123"
    )

    assert user.full_name == "Ayush Chaurasiya"


def test_invalid_email():

    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Ayush Chaurasiya",
            email="invalid-email",
            password="password123",
            confirm_password="password123"
        )


def test_password_mismatch():

    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Ayush Chaurasiya",
            email="ayush@example.com",
            password="password123",
            confirm_password="different123"
        )


def test_short_password():

    with pytest.raises(ValidationError):
        RegisterRequest(
            full_name="Ayush Chaurasiya",
            email="ius84ya@gmail.com",
            password="aayush123",
            confirm_password="123"
        )