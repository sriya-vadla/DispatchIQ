
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from apps.database import get_db
from apps.models.user import User
from apps.models.company import Company
from apps.models.role import Role
from apps.services.auth_service import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
        )

        user_id = payload.get("sub")

        if not user_id:
            raise credentials_exception

        token_company_id = payload.get("company_id")

    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(
        User.user_id == int(user_id)
    ).first()

    if not user or user.status != "Active":
        raise credentials_exception

    # Ensure the token still represents the user's current company.
    if token_company_id != user.company_id:
        raise credentials_exception

    # Confirm the user's current role still exists.
    role = db.query(Role).filter(
        Role.role_id == user.role_id
    ).first()

    if not role or payload.get("role") != role.role_name:
        raise credentials_exception

    # Company accounts must belong to an approved company.
    if user.company_id is not None:
        company = db.query(Company).filter(
            Company.company_id == user.company_id
        ).first()

        if not company or company.approval_status != "Approved":
            raise credentials_exception

    return user


def get_current_company_user(
    current_user: User = Depends(get_current_user),
):
    """
    Restrict tenant business endpoints to users
    belonging to an approved company.
    """
    if current_user.company_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A company account is required for this operation.",
        )

    return current_user
    if current_user.company_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A company account is required for this operation.",
        )

    return current_user