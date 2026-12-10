
import pytest
from passlib.context import CryptContext

from apps.services.security import (
    hash_password,
    verify_password,
    is_password_hashed,
)


def test_hash_password_returns_bcrypt_sha256_hash():
    hashed = hash_password("StrongPassword123!")

    assert hashed != "StrongPassword123!"
    assert hashed.startswith("$bcrypt-sha256$")


def test_verify_password_success():
    password = "StrongPassword123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_verify_password_failure():
    hashed = hash_password("StrongPassword123!")

    assert verify_password("WrongPassword123!", hashed) is False


def test_long_password_is_supported():
    password = "StrongPassword123!" * 10
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_legacy_bcrypt_hash_remains_verifiable():
    legacy_context = CryptContext(schemes=["bcrypt"])
    old_hash = legacy_context.hash("StrongPassword123!")

    assert verify_password("StrongPassword123!", old_hash) is True


@pytest.mark.parametrize(
    "prefix",
    ["$2a$", "$2b$", "$2y$", "$bcrypt-sha256$"],
)
def test_is_password_hashed_accepts_supported_prefixes(prefix):
    assert is_password_hashed(prefix + "samplehash") is True


def test_is_password_hashed_rejects_plain_password():
    assert is_password_hashed("StrongPassword123!") is False
