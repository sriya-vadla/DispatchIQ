
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.database import get_db
from apps.schemas.auth import LoginRequest, TokenResponse, UserInfo
from apps.services.auth_service import (
    authenticate_user,
    create_access_token
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

platform_router = APIRouter(
    prefix="/platform/auth",
    tags=["Platform Authentication"],
)


@router.post("/login", response_model=TokenResponse)
def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db)
):
    result = authenticate_user(
        db=db,
        email=credentials.email,
        password=credentials.password
    )

    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password, or account is not active.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = result["user"]
    role = result["role"]
    company = result["company"]
    if user.company_id is None or role.role_name == "Super Admin":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid company account credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user, role)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserInfo(
            user_id=user.user_id,
            company_id=user.company_id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            role=role.role_name,
            company_name=company.company_name if company else None
        )
    )


@platform_router.post("/login", response_model=TokenResponse)
def platform_login(
    credentials: LoginRequest,
    db: Session = Depends(get_db),
):
    result = authenticate_user(
        db=db,
        email=credentials.email,
        password=credentials.password,
    )

    if (
        not result
        or result["user"].company_id is not None
        or result["role"].role_name != "Super Admin"
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid platform administrator credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = result["user"]
    role = result["role"]
    access_token = create_access_token(user, role, scope="platform")

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserInfo(
            user_id=user.user_id,
            company_id=user.company_id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            role=role.role_name,
            company_name=None,
        ),
    )
