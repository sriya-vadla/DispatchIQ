from datetime import datetime, timedelta, timezone
from jose import jwt

from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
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

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    token = credentials.credentials

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Decode JWT and require expiration and subject claims.
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            options={
                "require_exp": True,
                "require_sub": True,
            },
        )

        user_id = payload.get("sub")

        if not user_id:
            raise credentials_exception

        # Safely validate the user ID.
        try:
            user_id = int(user_id)
        except (ValueError, TypeError):
            raise credentials_exception

        token_company_id = payload.get("company_id")
        token_scope = payload.get("scope")

        if token_scope not in ("company", "platform"):
             raise credentials_exception

    except JWTError:
        raise credentials_exception

    # Verify that the user exists and is active.
    user = db.query(User).filter(
        User.user_id == user_id
    ).first()

    if not user or user.status != "Active":
        raise credentials_exception

    # Verify that the token belongs to the user's company.
    if token_company_id != user.company_id:
        raise credentials_exception

    # Verify the user's current role.
    role = db.query(Role).filter(
        Role.role_id == user.role_id
    ).first()

    if not role or payload.get("role") != role.role_name:
        raise credentials_exception

    # Company users must belong to an approved company.
    if user.company_id is not None:
        company = db.query(Company).filter(
            Company.company_id == user.company_id
        ).first()

        if not company or company.approval_status != "Approved":
            raise credentials_exception

    # Store the signed token scope for platform authorization.
    user._dispatchiq_token_scope = token_scope

    return user


def get_current_company_user(current_user: User = Depends(get_current_user)):
    if (
        current_user.company_id is None
        or getattr(current_user, "_dispatchiq_token_scope", "company") != "company"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A valid company session is required for this operation.",
        )
    return current_user


def get_current_platform_super_admin(
    current_user: User = Depends(get_current_user),
):
    if (
        current_user.company_id is not None
        or current_user.role is None
        or current_user.role.role_name != "Super Admin"
        or getattr(current_user, "_dispatchiq_token_scope", "company") != "platform"
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A Super Admin platform session is required for this operation.",
        )

    return current_user

