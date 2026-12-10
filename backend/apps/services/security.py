
from passlib.context import CryptContext


pwd_context = CryptContext(
    schemes=["bcrypt_sha256", "bcrypt"],
    deprecated=["bcrypt"],
)


def hash_password(password: str) -> str:
    """Hash new passwords using bcrypt_sha256."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify both new bcrypt_sha256 and legacy bcrypt hashes."""
    return pwd_context.verify(plain_password, hashed_password)


def is_password_hashed(password: str) -> bool:
    """Check whether a stored password appears to be a supported hash."""
    return password.startswith(("$2a$", "$2b$", "$2y$", "$bcrypt-sha256$"))
