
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
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
)


if not JWT_SECRET_KEY or len(JWT_SECRET_KEY) < 32:
    raise RuntimeError("A valid JWT_SECRET_KEY is required.")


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


def create_access_token(user: User, role: Role):
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user.user_id),
        "company_id": user.company_id,
        "role": role.role_name,
        "exp": expires_at
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )
