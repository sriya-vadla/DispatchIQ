from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from apps.models.company import Company
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from jose import jwt

from apps.dependencies.auth import (
    get_current_user,
    get_current_company_user,
    get_current_platform_super_admin,
)
from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM


def make_credentials(user, **overrides):
    payload = {
        "sub": str(user.user_id),
        "company_id": user.company_id,
        "role": user.role.role_name,
        "scope": "company",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }
    payload.update(overrides)

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )
    return HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )


def test_get_current_user_success(db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    result = get_current_user(
        credentials=make_credentials(user),
        db=db_session,
    )

    assert result.user_id == user.user_id
    assert result._dispatchiq_token_scope == "company"


def test_get_current_user_rejects_nonexistent_user(db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    credentials = make_credentials(user, sub="999999")

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=credentials, db=db_session)

    assert exc.value.status_code == 401


def test_get_current_user_rejects_inactive_user(db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    user.status = "Inactive"
    db_session.commit()

    with pytest.raises(HTTPException) as exc:
        get_current_user(
            credentials=make_credentials(user),
            db=db_session,
        )

    assert exc.value.status_code == 401


def test_get_current_user_rejects_company_mismatch(db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    credentials = make_credentials(
        user,
        company_id=user.company_id + 999,
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=credentials, db=db_session)

    assert exc.value.status_code == 401


def test_get_current_user_rejects_role_mismatch(db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    credentials = make_credentials(user, role="Super Admin")

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=credentials, db=db_session)

    assert exc.value.status_code == 401


def test_get_current_user_rejects_unapproved_company(db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    company = db_session.query(Company).filter(
        Company.company_id == user.company_id
    ).first()

    company.approval_status = "Pending"
    db_session.commit()

    with pytest.raises(HTTPException) as exc:
        get_current_user(
            credentials=make_credentials(user),
            db=db_session,
        )

    assert exc.value.status_code == 401


def test_company_user_guard_rejects_platform_user():
    platform_user = SimpleNamespace(company_id=None)

    with pytest.raises(HTTPException) as exc:
        get_current_company_user(platform_user)

    assert exc.value.status_code == 403


def test_company_user_guard_accepts_company_user(auth_test_data):
    user = auth_test_data["company_admin"]

    assert get_current_company_user(user) is user


def test_platform_guard_rejects_company_user(auth_test_data):
    user = auth_test_data["company_admin"]
    user._dispatchiq_token_scope = "platform"

    with pytest.raises(HTTPException) as exc:
        get_current_platform_super_admin(user)

    assert exc.value.status_code == 403


def test_platform_guard_rejects_wrong_scope():
    user = SimpleNamespace(
        company_id=None,
        role=SimpleNamespace(role_name="Super Admin"),
        _dispatchiq_token_scope="company",
    )

    with pytest.raises(HTTPException) as exc:
        get_current_platform_super_admin(user)

    assert exc.value.status_code == 403


def test_platform_guard_rejects_wrong_role():
    user = SimpleNamespace(
        company_id=None,
        role=SimpleNamespace(role_name="Admin"),
        _dispatchiq_token_scope="platform",
    )

    with pytest.raises(HTTPException) as exc:
        get_current_platform_super_admin(user)

    assert exc.value.status_code == 403


def test_platform_guard_rejects_missing_role():
    user = SimpleNamespace(
        company_id=None,
        role=None,
        _dispatchiq_token_scope="platform",
    )

    with pytest.raises(HTTPException) as exc:
        get_current_platform_super_admin(user)

    assert exc.value.status_code == 403


def test_platform_guard_accepts_platform_super_admin(auth_test_data):
    user = auth_test_data["platform_admin"]
    user._dispatchiq_token_scope = "platform"

    assert get_current_platform_super_admin(user) is user
def test_get_current_user_rejects_empty_sub_claim(
    db_session, auth_test_data
):
    from jose import jwt
    from datetime import datetime, timedelta, timezone
    from fastapi import HTTPException
    from fastapi.security import HTTPAuthorizationCredentials
    from apps.dependencies.auth import get_current_user
    from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM

    token = jwt.encode(
        {
            "sub": "",
            "company_id": auth_test_data["company"].company_id,
            "role": "Admin",
            "scope": "company",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=credentials, db=db_session)

    assert exc.value.status_code == 401
def test_get_current_user_rejects_invalid_scope(db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    credentials = make_credentials(user, scope="invalid")

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=credentials, db=db_session)

    assert exc.value.status_code == 401


def test_get_current_user_rejects_missing_scope(db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    payload = {
        "sub": str(user.user_id),
        "company_id": user.company_id,
        "role": user.role.role_name,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    with pytest.raises(HTTPException) as exc:
        get_current_user(credentials=credentials, db=db_session)

    assert exc.value.status_code == 401


def test_company_user_guard_rejects_platform_scope(auth_test_data):
    user = auth_test_data["company_admin"]
    user._dispatchiq_token_scope = "platform"

    with pytest.raises(HTTPException) as exc:
        get_current_company_user(user)

    assert exc.value.status_code == 403