from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from apps.database import Base
import apps.models  # noqa: F401 - registers models with Base.metadata
from apps.dependencies.auth import get_current_platform_super_admin
from apps.models.company import Company
from apps.models.company_verification_token import CompanyVerificationToken
from apps.models.role import Role
from apps.models.user import User
from apps.schemas.company import CompanyRegistrationRequest
from apps.services.company_service import (
    register_company,
    verify_company_email,
    list_pending_companies,
    approve_company,
    reject_company,
    resend_company_verification,
    _verification_expiry,
)


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    session.add(Role(role_name="Admin"))
    session.commit()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def registration_payload(**overrides):
    values = {
        "company_name": "New Logistics Ltd",
        "registration_code": "new-logistics-01",
        "business_email": "company@dispatchiq.dev",
        "first_name": "Nia",
        "last_name": "Owner",
        "admin_email": "nia@dispatchiq.dev",
        "password": "SafePassword123!",
    }
    values.update(overrides)
    return CompanyRegistrationRequest(**values)


def test_registration_creates_pending_company_admin_and_hashed_token(db_session, monkeypatch):
    monkeypatch.setattr("apps.services.company_service.hash_password", lambda password: "hash")

    company, raw_token = register_company(db_session, registration_payload())

    admin = db_session.query(User).filter(User.company_id == company.company_id).one()
    token = db_session.query(CompanyVerificationToken).filter(
        CompanyVerificationToken.company_id == company.company_id
    ).one()

    assert company.registration_code == "NEW-LOGISTICS-01"
    assert company.approval_status == "Pending"
    assert company.email_verified_at is None
    assert admin.status == "Pending"
    assert admin.role.role_name == "Admin"
    assert token.token_hash != raw_token
    assert token.used_at is None


def test_verification_is_one_time_and_keeps_company_pending(db_session, monkeypatch):
    monkeypatch.setattr("apps.services.company_service.hash_password", lambda password: "hash")
    company, raw_token = register_company(db_session, registration_payload())

    verified_company = verify_company_email(db_session, raw_token)

    assert verified_company.company_id == company.company_id
    assert verified_company.email_verified_at is not None
    assert verified_company.approval_status == "Pending"

    with pytest.raises(HTTPException) as error:
        verify_company_email(db_session, raw_token)

    assert error.value.status_code == 400


def test_duplicate_company_registration_is_rejected(db_session, monkeypatch):
    monkeypatch.setattr("apps.services.company_service.hash_password", lambda password: "hash")
    register_company(db_session, registration_payload())

    with pytest.raises(HTTPException) as error:
        register_company(db_session, registration_payload(admin_email="another@dispatchiq.dev"))

    assert error.value.status_code == 409


def test_platform_dependency_requires_scoped_super_admin_session():
    super_admin = SimpleNamespace(
        company_id=None,
        role=SimpleNamespace(role_name="Super Admin"),
        _dispatchiq_token_scope="platform",
    )
    assert get_current_platform_super_admin(super_admin) is super_admin

    company_admin = SimpleNamespace(
        company_id=1,
        role=SimpleNamespace(role_name="Admin"),
        _dispatchiq_token_scope="company",
    )
    with pytest.raises(HTTPException) as error:
        get_current_platform_super_admin(company_admin)

    assert error.value.status_code == 403


def test_pending_companies_are_listed(db_session, monkeypatch):
    monkeypatch.setattr(
        "apps.services.company_service.hash_password",
        lambda password: "hash",
    )

    company, _ = register_company(db_session, registration_payload())

    pending = list_pending_companies(db_session)

    assert len(pending) == 1
    assert pending[0].company_id == company.company_id


def test_verified_company_can_be_approved(db_session, monkeypatch):
    monkeypatch.setattr(
        "apps.services.company_service.hash_password",
        lambda password: "hash",
    )

    company, raw_token = register_company(db_session, registration_payload())
    verify_company_email(db_session, raw_token)

    admin = db_session.query(User).filter(
        User.company_id == company.company_id
    ).one()

    approved = approve_company(db_session, company.company_id, admin)

    assert approved.approval_status == "Approved"
    assert approved.approved_by == admin.user_id
    assert approved.approved_at is not None
    assert approved.rejection_reason is None


def test_unverified_company_cannot_be_approved(db_session, monkeypatch):
    monkeypatch.setattr(
        "apps.services.company_service.hash_password",
        lambda password: "hash",
    )

    company, _ = register_company(db_session, registration_payload())

    admin = db_session.query(User).filter(
        User.company_id == company.company_id
    ).one()

    with pytest.raises(HTTPException) as error:
        approve_company(db_session, company.company_id, admin)

    assert error.value.status_code == 400
    assert company.approval_status == "Pending"


def test_pending_company_can_be_rejected(db_session, monkeypatch):
    monkeypatch.setattr(
        "apps.services.company_service.hash_password",
        lambda password: "hash",
    )

    company, _ = register_company(db_session, registration_payload())

    admin = db_session.query(User).filter(
        User.company_id == company.company_id
    ).one()

    rejected = reject_company(
        db_session,
        company.company_id,
        "Company registration details could not be verified.",
        admin,
    )

    assert rejected.approval_status == "Rejected"
    assert rejected.rejection_reason == (
        "Company registration details could not be verified."
    )
    assert rejected.approved_at is None


def test_approved_company_cannot_be_approved_again(db_session, monkeypatch):
    monkeypatch.setattr(
        "apps.services.company_service.hash_password",
        lambda password: "hash",
    )

    company, raw_token = register_company(db_session, registration_payload())
    verify_company_email(db_session, raw_token)

    admin = db_session.query(User).filter(
        User.company_id == company.company_id
    ).one()

    approve_company(db_session, company.company_id, admin)

    with pytest.raises(HTTPException) as error:
        approve_company(db_session, company.company_id, admin)

    assert error.value.status_code == 409

def test_resending_verification_invalidates_old_token(db_session, monkeypatch):
    monkeypatch.setattr(
        "apps.services.company_service.hash_password",
        lambda password: "hash",
    )

    company, old_token = register_company(
        db_session,
        registration_payload(),
    )

    new_token = resend_company_verification(
        db_session,
        company.registration_code,
        company.business_email,
    )

    assert new_token is not None
    assert new_token != old_token

    with pytest.raises(HTTPException) as error:
        verify_company_email(db_session, old_token)

    assert error.value.status_code == 400

    verified_company = verify_company_email(db_session, new_token)

    assert verified_company.email_verified_at is not None


def test_verification_token_cannot_be_reused(db_session, monkeypatch):
    monkeypatch.setattr(
        "apps.services.company_service.hash_password",
        lambda password: "hash",
    )

    company, raw_token = register_company(
        db_session,
        registration_payload(),
    )

    verify_company_email(db_session, raw_token)

    with pytest.raises(HTTPException) as error:
        verify_company_email(db_session, raw_token)

    assert error.value.status_code == 400

def test_verification_expiry_rejects_invalid_configuration(monkeypatch):
    monkeypatch.setenv("COMPANY_VERIFICATION_TOKEN_EXPIRE_MINUTES", "2")

    with pytest.raises(RuntimeError) as error:
        _verification_expiry()

    assert "must be between 5 and 10080" in str(error.value)


def test_verification_fails_when_token_record_cannot_be_retrieved(
    db_session, monkeypatch
):
    monkeypatch.setattr(
        "apps.services.company_service.hash_password",
        lambda password: "hash",
    )

    company, raw_token = register_company(
        db_session,
        registration_payload(),
    )

    original_query = db_session.query

    class MissingTokenQuery:
        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return None

    def query_with_missing_token(model):
        if model is CompanyVerificationToken:
            return MissingTokenQuery()
        return original_query(model)

    monkeypatch.setattr(db_session, "query", query_with_missing_token)

    with pytest.raises(HTTPException) as error:
        verify_company_email(db_session, raw_token)

    assert error.value.status_code == 400
    assert error.value.detail == "Company verification could not be completed."


def test_verification_fails_when_company_record_is_missing(
    db_session, monkeypatch
):
    monkeypatch.setattr(
        "apps.services.company_service.hash_password",
        lambda password: "hash",
    )

    company, raw_token = register_company(
        db_session,
        registration_payload(),
    )

    original_query = db_session.query

    class MissingCompanyQuery:
        def filter(self, *args, **kwargs):
            return self

        def first(self):
            return None

    def query_without_company(model):
        if model is Company:
            return MissingCompanyQuery()
        return original_query(model)

    monkeypatch.setattr(db_session, "query", query_without_company)

    with pytest.raises(HTTPException) as error:
        verify_company_email(db_session, raw_token)

    assert error.value.status_code == 400
    assert error.value.detail == "Company registration is unavailable."
