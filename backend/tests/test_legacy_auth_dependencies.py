
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from jose import jwt

from apps.dependencies import (
    get_current_user,
    get_current_company_user,
)
from apps.models.company import Company
from apps.models.role import Role
from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM


def make_token(user, **overrides):
    payload = {
        "sub": str(user.user_id),
        "company_id": user.company_id,
        "role": user.role.role_name,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }
    payload.update(overrides)

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )


def test_legacy_get_current_user_success(db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    result = get_current_user(
        token=make_token(user),
        db=db_session,
    )

    assert result.user_id == user.user_id


def test_legacy_get_current_user_rejects_invalid_token(db_session):
    with pytest.raises(HTTPException) as error:
        get_current_user(token="invalid-token", db=db_session)

    assert error.value.status_code == 401


def test_legacy_get_current_user_rejects_missing_user_id(
    db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    token = make_token(user, sub=None)

    with pytest.raises(HTTPException) as error:
        get_current_user(token=token, db=db_session)

    assert error.value.status_code == 401


def test_legacy_get_current_user_rejects_nonexistent_user(
    db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    token = make_token(user, sub="999999")

    with pytest.raises(HTTPException) as error:
        get_current_user(token=token, db=db_session)

    assert error.value.status_code == 401


def test_legacy_get_current_user_rejects_inactive_user(
    db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    user.status = "Inactive"
    db_session.commit()

    with pytest.raises(HTTPException) as error:
        get_current_user(
            token=make_token(user),
            db=db_session,
        )

    assert error.value.status_code == 401


def test_legacy_get_current_user_rejects_company_mismatch(
    db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    token = make_token(user, company_id=user.company_id + 999)

    with pytest.raises(HTTPException) as error:
        get_current_user(token=token, db=db_session)

    assert error.value.status_code == 401


def test_legacy_get_current_user_rejects_role_mismatch(
    db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    token = make_token(user, role="Super Admin")

    with pytest.raises(HTTPException) as error:
        get_current_user(token=token, db=db_session)

    assert error.value.status_code == 401


def test_legacy_get_current_user_rejects_unapproved_company(
    db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    company = db_session.query(Company).filter(
        Company.company_id == user.company_id
    ).first()

    company.approval_status = "Pending"
    db_session.commit()

    with pytest.raises(HTTPException) as error:
        get_current_user(
            token=make_token(user),
            db=db_session,
        )

    assert error.value.status_code == 401


def test_legacy_get_current_user_accepts_platform_user(
    db_session, auth_test_data
):
    user = auth_test_data["platform_admin"]

    result = get_current_user(
        token=make_token(user),
        db=db_session,
    )

    assert result.user_id == user.user_id


def test_legacy_company_guard_accepts_company_user(auth_test_data):
    user = auth_test_data["company_admin"]

    assert get_current_company_user(user) is user


def test_legacy_company_guard_rejects_platform_user(auth_test_data):
    user = auth_test_data["platform_admin"]

    with pytest.raises(HTTPException) as error:
        get_current_company_user(user)

    assert error.value.status_code == 403
def test_legacy_get_current_user_rejects_missing_sub_claim(
    db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    payload = {
        "company_id": user.company_id,
        "role": user.role.role_name,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    with pytest.raises(HTTPException) as error:
        get_current_user(token=token, db=db_session)

    assert error.value.status_code == 401