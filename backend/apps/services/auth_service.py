
import os
from datetime import datetime, timedelta, timezone

from jose import jwt
from sqlalchemy.orm import Session

from apps.models.user import User
from apps.models.company import Company
from apps.models.role import Role
from apps.services.security import verify_password


JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
def _load_access_token_expiry() -> int:
    value = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")

    try:
        minutes = int(value)
    except (TypeError, ValueError) as exc:
        raise RuntimeError(
            "ACCESS_TOKEN_EXPIRE_MINUTES must be an integer between 1 and 1440."
        ) from exc

    if not 1 <= minutes <= 1440:
        raise RuntimeError(
            "ACCESS_TOKEN_EXPIRE_MINUTES must be between 1 and 1440."
        )

    return minutes


ACCESS_TOKEN_EXPIRE_MINUTES = _load_access_token_expiry()


if not JWT_SECRET_KEY or len(JWT_SECRET_KEY) < 32:
    raise RuntimeError("A valid JWT_SECRET_KEY is required.")

if JWT_ALGORITHM != "HS256":
    raise RuntimeError("Only HS256 is currently supported.")


def authenticate_user(
    db: Session,
    email: str,
    password: str
):
    user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    if user.status != "Active":
        return None

    company = None

    # Company employees must belong to an approved company.
    if user.company_id is not None:
        company = (
            db.query(Company)
            .filter(Company.company_id == user.company_id)
            .first()
        )

        if not company or company.approval_status != "Approved":
            return None

    role = (
        db.query(Role)
        .filter(Role.role_id == user.role_id)
        .first()
    )

    if not role:
        return None

    return {
        "user": user,
        "role": role,
        "company": company
    }


def create_access_token(
    user: User,
    role: Role,
    scope: str = "company"
):
    # Only the dedicated platform administrator can receive
    # a platform-scoped JWT.
    if scope == "platform":
        if user.company_id is not None or role.role_name != "Super Admin":
            raise ValueError("Invalid platform account.")

    elif scope == "company":
        if user.company_id is None or role.role_name == "Super Admin":
            raise ValueError("Invalid company account.")

    else:
        raise ValueError("Invalid authentication scope.")

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user.user_id),
        "company_id": user.company_id,
        "role": role.role_name,
        "scope": scope,
        "exp": expires_at
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )
