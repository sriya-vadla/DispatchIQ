import hashlib
import os
import secrets
from datetime import datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import update
from sqlalchemy.orm import Session
from apps.models.company import Company
from apps.models.company_verification_token import CompanyVerificationToken
from apps.models.role import Role
from apps.models.user import User
from apps.schemas.company import CompanyRegistrationRequest
from apps.services.email_service import send_company_verification_email
from apps.services.security import hash_password

VERIFICATION_PURPOSE = "email_verification"
GENERIC_RESEND_MESSAGE = "If the registration details are valid, a verification email has been sent."


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _verification_expiry() -> datetime:
    minutes = int(os.getenv("COMPANY_VERIFICATION_TOKEN_EXPIRE_MINUTES", "1440"))
    if minutes < 5 or minutes > 10080:
        raise RuntimeError("COMPANY_VERIFICATION_TOKEN_EXPIRE_MINUTES must be between 5 and 10080.")
    return datetime.utcnow() + timedelta(minutes=minutes)


def _create_verification_token(db: Session, company: Company) -> str:
    raw_token = secrets.token_urlsafe(32)
    db.add(CompanyVerificationToken(
        company_id=company.company_id,
        token_hash=_token_hash(raw_token),
        purpose=VERIFICATION_PURPOSE,
        expires_at=_verification_expiry(),
    ))
    return raw_token


def register_company(db: Session, data: CompanyRegistrationRequest) -> tuple[Company, str]:
    existing_company = db.query(Company).filter(
        (Company.registration_code == data.registration_code)
        | (Company.business_email == str(data.business_email))
    ).first()
    if existing_company:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A company with this registration code or business email already exists.",
        )

    if db.query(User).filter(User.email == str(data.admin_email)).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this administrator email already exists.",
        )

    admin_role = db.query(Role).filter(Role.role_name == "Admin").first()
    if not admin_role:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Company onboarding is not configured.",
        )

    company = Company(
        company_name=data.company_name.strip(),
        registration_code=data.registration_code,
        business_email=str(data.business_email).lower(),
        approval_status="Pending",
    )
    db.add(company)
    db.flush()

    db.add(User(
        company_id=company.company_id,
        first_name=data.first_name.strip(),
        last_name=data.last_name.strip(),
        email=str(data.admin_email).lower(),
        password_hash=hash_password(data.password),
        role_id=admin_role.role_id,
        status="Pending",
    ))
    raw_token = _create_verification_token(db, company)
    db.commit()
    db.refresh(company)
    return company, raw_token



def verify_company_email(db: Session, raw_token: str) -> Company:
    now = datetime.utcnow()

    # Atomically consume the token only if it is still valid and unused.
    result = db.execute(
        update(CompanyVerificationToken)
        .where(
            CompanyVerificationToken.token_hash == _token_hash(raw_token),
            CompanyVerificationToken.purpose == VERIFICATION_PURPOSE,
            CompanyVerificationToken.used_at.is_(None),
            CompanyVerificationToken.expires_at > now,
        )
        .values(used_at=now)
        .execution_options(synchronize_session=False)
    )

    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The verification token is invalid or expired.",
        )

    token = db.query(CompanyVerificationToken).filter(
        CompanyVerificationToken.token_hash == _token_hash(raw_token),
        CompanyVerificationToken.used_at == now,
    ).first()

    if not token:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Company verification could not be completed.",
        )

    company = db.query(Company).filter(
        Company.company_id == token.company_id
    ).first()

    if not company:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Company registration is unavailable.",
        )

    company.email_verified_at = now

    db.commit()
    db.refresh(company)

    return company



def resend_company_verification(
    db: Session,
    registration_code: str,
    business_email: str,
) -> str | None:

    company = (
        db.query(Company)
        .filter(
            Company.registration_code == registration_code,
            Company.business_email == business_email.lower(),
            Company.email_verified_at.is_(None),
            Company.approval_status == "Pending",
        )
        .with_for_update()
        .first()
    )

    if not company:
        return None

    now = datetime.utcnow()

    # Invalidate all previously unused verification tokens.
    db.execute(
        update(CompanyVerificationToken)
        .where(
            CompanyVerificationToken.company_id == company.company_id,
            CompanyVerificationToken.purpose == VERIFICATION_PURPOSE,
            CompanyVerificationToken.used_at.is_(None),
        )
        .values(used_at=now)
        .execution_options(synchronize_session=False)
    )

    raw_token = _create_verification_token(db, company)

    db.commit()

    return raw_token


def list_pending_companies(db: Session):
    return (
        db.query(Company)
        .filter(Company.approval_status == "Pending")
        .order_by(Company.created_at.asc())
        .all()
    )


def get_company_for_platform_review(db: Session, company_id: int):
    company = (
        db.query(Company)
        .filter(Company.company_id == company_id)
        .first()
    )

    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company not found.",
        )

    return company


def approve_company(db: Session, company_id: int, admin: User):
    company = get_company_for_platform_review(db, company_id)

    if company.approval_status != "Pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only pending companies can be approved.",
        )

    if company.email_verified_at is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Company email must be verified before approval.",
        )

    company.approval_status = "Approved"
    company.approved_by = admin.user_id
    company.approved_at = datetime.utcnow()
    company.rejection_reason = None

    db.commit()
    db.refresh(company)

    return company


def reject_company(
    db: Session,
    company_id: int,
    reason: str,
    admin: User,
):
    company = get_company_for_platform_review(db, company_id)

    if company.approval_status != "Pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Only pending companies can be rejected.",
        )

    if not reason.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A rejection reason is required.",
        )

    company.approval_status = "Rejected"
    company.approved_by = admin.user_id
    company.approved_at = None
    company.rejection_reason = reason.strip()

    db.commit()
    db.refresh(company)

    return company
