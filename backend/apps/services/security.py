
from passlib.context import CryptContext

# Password hashing configuration
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str) -> str:
    """Convert a plain-text password into a secure bcrypt hash."""
    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """Verify a password against its stored bcrypt hash."""
    return pwd_context.verify(plain_password, hashed_password)


def is_password_hashed(password: str) -> bool:
    """Check whether the stored password appears to be bcrypt-hashed."""
    return password.startswith(("$2a$", "$2b$", "$2y$"))
