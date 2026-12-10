
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch
from apps.services import company_service
import pytest
from fastapi import HTTPException
from jose import jwt

from apps.models.company import Company
from apps.models.company_verification_token import CompanyVerificationToken
from apps.models.role import Role
from apps.models.user import User
from apps.schemas.company import CompanyRegistrationRequest
from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM
from apps.services.security import hash_password


BASE_URL = "/companies"
PLATFORM_URL = "/platform/companies"


def platform_headers(user):
    token = jwt.encode(
        {
            "sub": str(user.user_id),
            "company_id": user.company_id,
            "role": "Super Admin",
            "scope": "platform",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    return {"Authorization": f"Bearer {token}"}


def registration_payload(**overrides):
    data = {
        "company_name": "Test Logistics",
        "registration_code": "TEST-LOG-001",
        "business_email": "business@testlogistics.com",
        "first_name": "Test",
        "last_name": "Admin",
        "admin_email": "admin@testlogistics.com",
        "password": "StrongPassword123!",
    }
    data.update(overrides)
    return data


def register_company(client, **overrides):
    return client.post(
        f"{BASE_URL}/register",
        json=registration_payload(**overrides),
    )


def create_pending_company(db_session, **overrides):
    values = {
        "company_name": "Pending Logistics",
        "registration_code": f"PENDING-{secrets.token_hex(4).upper()}",
        "business_email": f"pending-{secrets.token_hex(4)}@test.com",
        "approval_status": "Pending",
    }
    values.update(overrides)

    company = Company(**values)
    db_session.add(company)
    db_session.commit()
    db_session.refresh(company)
    return company


def create_verification_token(db_session, company, **overrides):
    raw_token = secrets.token_urlsafe(32)

    values = {
        "company_id": company.company_id,
        "token_hash": hashlib.sha256(
            raw_token.encode("utf-8")
        ).hexdigest(),
        "purpose": "email_verification",
        "expires_at": datetime.utcnow() + timedelta(hours=1),
        "used_at": None,
    }
    values.update(overrides)

    token = CompanyVerificationToken(**values)
    db_session.add(token)
    db_session.commit()
    return raw_token, token


# --------------------------------------------------
# REGISTRATION
# --------------------------------------------------

@patch("apps.routes.company.send_company_verification_email")
def test_register_company_success(mock_email, client, db_session, auth_test_data):
    response = register_company(client)

    assert response.status_code == 201
    body = response.json()

    assert body["approval_status"] == "Pending"
    assert body["email_verified"] is False
    assert body["registration_code"] == "TEST-LOG-001"
    mock_email.assert_called_once()


def test_register_company_normalizes_registration_code(
    client, auth_test_data
):
    response = register_company(
        client,
        registration_code="  test-log-002  ",
    )

    assert response.status_code == 201
    assert response.json()["registration_code"] == "TEST-LOG-002"


def test_register_duplicate_registration_code(client, auth_test_data):
    first = register_company(client)
    assert first.status_code == 201

    response = register_company(
        client,
        business_email="another@test.com",
        admin_email="anotheradmin@test.com",
    )

    assert response.status_code == 409


def test_register_duplicate_business_email(client, auth_test_data):
    first = register_company(client)
    assert first.status_code == 201

    response = register_company(
        client,
        registration_code="ANOTHER-001",
        admin_email="anotheradmin@test.com",
    )

    assert response.status_code == 409


def test_register_duplicate_admin_email(client, db_session, auth_test_data):
    response = register_company(client)
    assert response.status_code == 201

    existing_user = db_session.query(User).filter(
        User.email == "admin@testlogistics.com"
    ).first()

    assert existing_user is not None

    response = register_company(
        client,
        registration_code="NEW-REG-001",
        business_email="newbusiness@test.com",
    )

    assert response.status_code == 409


def test_register_invalid_company_name(client):
    response = register_company(client, company_name="A")
    assert response.status_code == 422


def test_register_invalid_registration_code(client):
    response = register_company(
        client,
        registration_code="INVALID CODE!",
    )
    assert response.status_code == 422


def test_register_invalid_business_email(client):
    response = register_company(
        client,
        business_email="invalid-email",
    )
    assert response.status_code == 422


def test_register_short_password(client):
    response = register_company(client, password="short")
    assert response.status_code == 422


def test_register_missing_admin_role(client, db_session):
    db_session.query(Role).filter(
        Role.role_name == "Admin"
    ).delete(synchronize_session=False)
    db_session.commit()

    response = register_company(client)

    assert response.status_code == 503


def test_register_company_sends_email_failure(client, auth_test_data):
    with patch(
        "apps.routes.company.send_company_verification_email",
        side_effect=RuntimeError("Email service unavailable"),
    ):
        with pytest.raises(RuntimeError):
            register_company(client)


# --------------------------------------------------
# EMAIL VERIFICATION
# --------------------------------------------------

def test_verify_company_email_success(client, db_session, auth_test_data):
    response = register_company(client)
    assert response.status_code == 201

    token = db_session.query(CompanyVerificationToken).first()
    assert token is not None

    # Registration stores only the token hash.
    raw_token = None

    # Generate a fresh token directly for this verification test.
    company = db_session.query(Company).filter(
        Company.registration_code == "TEST-LOG-001"
    ).first()

    raw_token, token_record = create_verification_token(
        db_session, company
    )

    response = client.post(
        f"{BASE_URL}/verify-email",
        json={"token": raw_token},
    )

    assert response.status_code == 200
    assert response.json()["email_verified_at"] is not None

    db_session.refresh(token_record)
    assert token_record.used_at is not None


def test_verify_invalid_token(client):
    response = client.post(
        f"{BASE_URL}/verify-email",
        json={"token": "x" * 32},
    )

    assert response.status_code == 400


def test_verify_expired_token(client, db_session):
    company = create_pending_company(db_session)

    raw_token, _ = create_verification_token(
        db_session,
        company,
        expires_at=datetime.utcnow() - timedelta(minutes=5),
    )

    response = client.post(
        f"{BASE_URL}/verify-email",
        json={"token": raw_token},
    )

    assert response.status_code == 400


def test_verify_used_token(client, db_session):
    company = create_pending_company(db_session)

    raw_token, _ = create_verification_token(
        db_session,
        company,
        used_at=datetime.utcnow() - timedelta(minutes=1),
    )

    response = client.post(
        f"{BASE_URL}/verify-email",
        json={"token": raw_token},
    )

    assert response.status_code == 400


def test_verify_wrong_purpose_token(client, db_session):
    company = create_pending_company(db_session)

    raw_token, _ = create_verification_token(
        db_session,
        company,
        purpose="other_purpose",
    )

    response = client.post(
        f"{BASE_URL}/verify-email",
        json={"token": raw_token},
    )

    assert response.status_code == 400


def test_verify_token_too_short(client):
    response = client.post(
        f"{BASE_URL}/verify-email",
        json={"token": "short"},
    )

    assert response.status_code == 422


def test_verify_token_reuse(client, db_session):
    company = create_pending_company(db_session)
    raw_token, _ = create_verification_token(db_session, company)

    first = client.post(
        f"{BASE_URL}/verify-email",
        json={"token": raw_token},
    )
    assert first.status_code == 200

    second = client.post(
        f"{BASE_URL}/verify-email",
        json={"token": raw_token},
    )
    assert second.status_code == 400


# --------------------------------------------------
# RESEND VERIFICATION
# --------------------------------------------------

@patch("apps.routes.company.send_company_verification_email")
def test_resend_verification_success(mock_email, client, db_session, auth_test_data):
    response = register_company(client)
    assert response.status_code == 201
    mock_email.reset_mock()
    response = client.post(
        f"{BASE_URL}/resend-verification",
        json={
            "registration_code": "TEST-LOG-001",
            "business_email": "business@testlogistics.com",
        },
    )

    assert response.status_code == 202
    mock_email.assert_called_once()


def test_resend_unknown_company(client):
    response = client.post(
        f"{BASE_URL}/resend-verification",
        json={
            "registration_code": "UNKNOWN-001",
            "business_email": "unknown@test.com",
        },
    )

    assert response.status_code == 202

def test_resend_verified_company(client, db_session):
    company = create_pending_company(
        db_session,
        email_verified_at=datetime.utcnow()
    )

    response = client.post(
        f"{BASE_URL}/resend-verification",
        json={
            "registration_code": company.registration_code,
            "business_email": company.business_email,
        },
    )

    assert response.status_code == 202


def test_resend_invalidates_old_token(client, db_session):
    company = create_pending_company(db_session)
    old_raw_token, old_token = create_verification_token(
        db_session, company
    )

    response = client.post(
        f"{BASE_URL}/resend-verification",
        json={
            "registration_code": company.registration_code,
            "business_email": company.business_email,
        },
    )

    assert response.status_code == 202

    db_session.refresh(old_token)
    assert old_token.used_at is not None

    old_verification = client.post(
        f"{BASE_URL}/verify-email",
        json={"token": old_raw_token},
    )
    assert old_verification.status_code == 400


def test_resend_invalid_email(client):
    response = client.post(
        f"{BASE_URL}/resend-verification",
        json={
            "registration_code": "TEST-001",
            "business_email": "not-an-email",
        },
    )

    assert response.status_code == 422


# --------------------------------------------------
# PLATFORM COMPANY MANAGEMENT
# --------------------------------------------------

def test_pending_companies_requires_authentication(client):
    response = client.get(f"{PLATFORM_URL}/pending")
    assert response.status_code in (401, 403)


def test_pending_companies_success(
    client, db_session, auth_test_data
):
    company = create_pending_company(db_session)

    response = client.get(
        f"{PLATFORM_URL}/pending",
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 200
    assert any(
        item["company_id"] == company.company_id
        for item in response.json()
    )


def test_pending_companies_empty(client, auth_test_data):
    response = client.get(
        f"{PLATFORM_URL}/pending",
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_company_details_success(
    client, db_session, auth_test_data
):
    company = create_pending_company(db_session)

    response = client.get(
        f"{PLATFORM_URL}/{company.company_id}",
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 200
    assert response.json()["company_id"] == company.company_id


def test_get_company_details_not_found(
    client, auth_test_data
):
    response = client.get(
        f"{PLATFORM_URL}/999999",
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 404


# --------------------------------------------------
# APPROVAL
# --------------------------------------------------

def test_approve_company_success(
    client, db_session, auth_test_data
):
    company = create_pending_company(
        db_session,
        email_verified_at=datetime.utcnow(),
    )

    response = client.post(
        f"{PLATFORM_URL}/{company.company_id}/approve",
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 200
    assert response.json()["approval_status"] == "Approved"


def test_approve_unverified_company(
    client, db_session, auth_test_data
):
    company = create_pending_company(db_session)

    response = client.post(
        f"{PLATFORM_URL}/{company.company_id}/approve",
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 400


def test_approve_already_approved_company(
    client, db_session, auth_test_data
):
    company = create_pending_company(
        db_session,
        approval_status="Approved",
        email_verified_at=datetime.utcnow(),
    )

    response = client.post(
        f"{PLATFORM_URL}/{company.company_id}/approve",
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 409


def test_approve_company_not_found(client, auth_test_data):
    response = client.post(
        f"{PLATFORM_URL}/999999/approve",
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 404


# --------------------------------------------------
# REJECTION
# --------------------------------------------------

def test_reject_company_success(
    client, db_session, auth_test_data
):
    company = create_pending_company(db_session)

    response = client.post(
        f"{PLATFORM_URL}/{company.company_id}/reject",
        json={"reason": "Incomplete documentation"},
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 200
    assert response.json()["approval_status"] == "Rejected"
    assert response.json()["rejection_reason"] == "Incomplete documentation"


def test_reject_company_blank_reason(
    client, db_session, auth_test_data
):
    company = create_pending_company(db_session)

    response = client.post(
        f"{PLATFORM_URL}/{company.company_id}/reject",
        json={"reason": "   "},
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 400


def test_reject_company_non_text_reason(
    client, db_session, auth_test_data
):
    company = create_pending_company(db_session)

    response = client.post(
        f"{PLATFORM_URL}/{company.company_id}/reject",
        json={"reason": 123},
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 422


def test_reject_company_missing_reason(
    client, db_session, auth_test_data
):
    company = create_pending_company(db_session)

    response = client.post(
        f"{PLATFORM_URL}/{company.company_id}/reject",
        json={},
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 400


def test_reject_already_approved_company(
    client, db_session, auth_test_data
):
    company = create_pending_company(
        db_session,
        approval_status="Approved",
    )

    response = client.post(
        f"{PLATFORM_URL}/{company.company_id}/reject",
        json={"reason": "Not eligible"},
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 409


def test_reject_company_not_found(client, auth_test_data):
    response = client.post(
        f"{PLATFORM_URL}/999999/reject",
        json={"reason": "Not eligible"},
        headers=platform_headers(auth_test_data["platform_admin"]),
    )

    assert response.status_code == 404

@pytest.mark.parametrize("minutes", ["4", "10081"])
def test_verification_expiry_rejects_invalid_configuration(
    monkeypatch, minutes
):
    monkeypatch.setenv(
        "COMPANY_VERIFICATION_TOKEN_EXPIRE_MINUTES",
        minutes,
    )

    with pytest.raises(RuntimeError):
        company_service._verification_expiry()


def test_verify_company_email_token_record_missing():
    db = MagicMock()
    db.execute.return_value.rowcount = 1

    token_query = MagicMock()
    token_query.filter.return_value = token_query
    token_query.first.return_value = None
    db.query.return_value = token_query

    with pytest.raises(HTTPException) as exc:
        company_service.verify_company_email(db, "test-token")

    assert exc.value.status_code == 400
    db.rollback.assert_called_once()


def test_verify_company_email_company_missing():
    db = MagicMock()
    db.execute.return_value.rowcount = 1

    token = MagicMock()
    token.company_id = 999

    token_query = MagicMock()
    token_query.filter.return_value = token_query
    token_query.first.return_value = token

    company_query = MagicMock()
    company_query.filter.return_value = company_query
    company_query.first.return_value = None

    db.query.side_effect = [token_query, company_query]

    with pytest.raises(HTTPException) as exc:
        company_service.verify_company_email(db, "test-token")

    assert exc.value.status_code == 400
    db.rollback.assert_called_once()
