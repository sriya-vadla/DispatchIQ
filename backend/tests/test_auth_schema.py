
import pytest
from pydantic import ValidationError

from apps.schemas.auth import LoginRequest


def test_login_accepts_valid_password():
    request = LoginRequest(
        email="test@example.com",
        password="StrongPassword123!",
    )
    assert request.password == "StrongPassword123!"


def test_login_rejects_empty_password():
    with pytest.raises(ValidationError):
        LoginRequest(email="test@example.com", password="")


def test_login_rejects_password_over_256_characters():
    with pytest.raises(ValidationError):
        LoginRequest(
            email="test@example.com",
            password="A" * 257,
        )


def test_login_accepts_password_of_256_characters():
    request = LoginRequest(
        email="test@example.com",
        password="A" * 256,
    )
    assert len(request.password) == 256
