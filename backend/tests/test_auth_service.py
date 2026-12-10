
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from apps.services import auth_service


def make_user(
    company_id=1,
    status="Active",
    user_id=1,
    role_id=1,
):
    return SimpleNamespace(
        user_id=user_id,
        company_id=company_id,
        status=status,
        role_id=role_id,
        password_hash="hashed-password",
    )


def make_role(role_name="Admin"):
    return SimpleNamespace(
        role_id=1,
        role_name=role_name,
    )


def make_company(approval_status="Approved"):
    return SimpleNamespace(
        company_id=1,
        approval_status=approval_status,
    )


def make_db(*results):
    db = MagicMock()
    queries = []

    for result in results:
        query = MagicMock()
        query.filter.return_value.first.return_value = result
        queries.append(query)

    db.query.side_effect = queries
    return db


def test_authenticate_user_rejects_wrong_password(monkeypatch):
    user = make_user()
    db = make_db(user)

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: False,
    )

    result = auth_service.authenticate_user(
        db, "test@example.com", "wrong-password"
    )

    assert result is None


def test_authenticate_user_rejects_inactive_user(monkeypatch):
    user = make_user(status="Inactive")
    db = make_db(user)

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: True,
    )

    result = auth_service.authenticate_user(
        db, "test@example.com", "password"
    )

    assert result is None


def test_authenticate_user_rejects_missing_company(monkeypatch):
    user = make_user()
    db = make_db(user, None)

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: True,
    )

    result = auth_service.authenticate_user(
        db, "test@example.com", "password"
    )

    assert result is None


def test_authenticate_user_rejects_unapproved_company(monkeypatch):
    user = make_user()
    company = make_company("Pending")
    db = make_db(user, company)

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: True,
    )

    result = auth_service.authenticate_user(
        db, "test@example.com", "password"
    )

    assert result is None


def test_authenticate_user_rejects_missing_role(monkeypatch):
    user = make_user(company_id=None)
    db = make_db(user, None)

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: True,
    )

    result = auth_service.authenticate_user(
        db, "test@example.com", "password"
    )

    assert result is None


def test_create_token_rejects_invalid_platform_account():
    user = make_user(company_id=1)
    role = make_role("Super Admin")

    with pytest.raises(ValueError, match="Invalid platform account"):
        auth_service.create_access_token(
            user, role, scope="platform"
        )


def test_create_token_rejects_invalid_company_account():
    user = make_user(company_id=None)
    role = make_role("Admin")

    with pytest.raises(ValueError, match="Invalid company account"):
        auth_service.create_access_token(
            user, role, scope="company"
        )


def test_create_token_rejects_super_admin_company_scope():
    user = make_user(company_id=1)
    role = make_role("Super Admin")

    with pytest.raises(ValueError, match="Invalid company account"):
        auth_service.create_access_token(
            user, role, scope="company"
        )


def test_create_token_rejects_invalid_scope():
    user = make_user()
    role = make_role("Admin")

    with pytest.raises(ValueError, match="Invalid authentication scope"):
        auth_service.create_access_token(
            user, role, scope="invalid"
        )

from jose import jwt


def test_authenticate_user_rejects_unknown_email():
    db = make_db(None)

    result = auth_service.authenticate_user(
        db, "unknown@example.com", "password"
    )

    assert result is None


def test_authenticate_user_success(monkeypatch):
    user = make_user()
    company = make_company()
    role = make_role("Admin")
    db = make_db(user, company, role)

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: True,
    )

    result = auth_service.authenticate_user(
        db, "test@example.com", "password"
    )

    assert result["user"] is user
    assert result["company"] is company
    assert result["role"] is role


def test_authenticate_platform_user_success(monkeypatch):
    user = make_user(company_id=None)
    role = make_role("Super Admin")
    db = make_db(user, role)

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: True,
    )

    result = auth_service.authenticate_user(
        db, "admin@example.com", "password"
    )

    assert result["user"] is user
    assert result["role"] is role
    assert result["company"] is None


def test_create_company_access_token_success():
    user = make_user(company_id=1)
    role = make_role("Admin")

    token = auth_service.create_access_token(
        user, role, scope="company"
    )

    payload = jwt.decode(
        token,
        auth_service.JWT_SECRET_KEY,
        algorithms=[auth_service.JWT_ALGORITHM],
    )

    assert payload["sub"] == str(user.user_id)
    assert payload["company_id"] == user.company_id
    assert payload["role"] == "Admin"
    assert payload["scope"] == "company"


def test_create_platform_access_token_success():
    user = make_user(company_id=None)
    role = make_role("Super Admin")

    token = auth_service.create_access_token(
        user, role, scope="platform"
    )

    payload = jwt.decode(
        token,
        auth_service.JWT_SECRET_KEY,
        algorithms=[auth_service.JWT_ALGORITHM],
    )

    assert payload["sub"] == str(user.user_id)
    assert payload["company_id"] is None
    assert payload["role"] == "Super Admin"
    assert payload["scope"] == "platform"

import importlib


def test_auth_service_rejects_missing_jwt_secret(monkeypatch):
    with monkeypatch.context() as m:
        m.delenv("JWT_SECRET_KEY", raising=False)

        with pytest.raises(
            RuntimeError,
            match="A valid JWT_SECRET_KEY is required",
        ):
            importlib.reload(auth_service)

    # Restore the module using the original environment.
    importlib.reload(auth_service)


def test_auth_service_rejects_unsupported_algorithm(monkeypatch):
    with monkeypatch.context() as m:
        m.setenv("JWT_SECRET_KEY", auth_service.JWT_SECRET_KEY)
        m.setenv("JWT_ALGORITHM", "RS512")

        with pytest.raises(
            RuntimeError,
            match="Only HS256 is currently supported",
        ):
            importlib.reload(auth_service)

    # Restore the original module configuration.
    importlib.reload(auth_service)
@pytest.mark.parametrize("value", ["0", "-1", "1441", "invalid"])
def test_access_token_expiry_rejects_invalid_configuration(
    monkeypatch, value
):
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", value)

    with pytest.raises(RuntimeError):
        auth_service._load_access_token_expiry()


@pytest.mark.parametrize("value", ["1", "60", "1440"])
def test_access_token_expiry_accepts_valid_configuration(
    monkeypatch, value
):
    monkeypatch.setenv("ACCESS_TOKEN_EXPIRE_MINUTES", value)

    assert auth_service._load_access_token_expiry() == int(value)