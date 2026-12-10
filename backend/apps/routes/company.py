
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.database import get_db
from apps.dependencies.auth import get_current_platform_super_admin
from apps.models.user import User
from apps.models.company import Company
from apps.schemas.company import (
    CompanyEmailVerificationRequest,
    CompanyEmailVerificationResponse,
    CompanyRegistrationRequest,
    CompanyRegistrationResponse,
    CompanyVerificationResendRequest,
    GenericMessageResponse,
)
from apps.services.company_service import (
    GENERIC_RESEND_MESSAGE,
    register_company,
    resend_company_verification,
    verify_company_email,
    list_pending_companies,
    get_company_for_platform_review,
    approve_company,
    reject_company,
)
from apps.services.email_service import send_company_verification_email


router = APIRouter(prefix="/companies", tags=["Company Onboarding"])

platform_router = APIRouter(
    prefix="/platform/companies",
    tags=["Platform Company Management"],
    dependencies=[Depends(get_current_platform_super_admin)],
)


# ---------------- PUBLIC COMPANY ONBOARDING ----------------

@router.post(
    "/register",
    response_model=CompanyRegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_company_endpoint(
    data: CompanyRegistrationRequest,
    db: Session = Depends(get_db),
):
    company, raw_token = register_company(db, data)
    send_company_verification_email(company.business_email, raw_token)

    return CompanyRegistrationResponse(
        company_id=company.company_id,
        registration_code=company.registration_code,
        approval_status=company.approval_status,
        email_verified=company.email_verified_at is not None,
        message="Registration received. Verify the company email before Super Admin review.",
    )


@router.post(
    "/verify-email",
    response_model=CompanyEmailVerificationResponse,
)
def verify_company_email_endpoint(
    data: CompanyEmailVerificationRequest,
    db: Session = Depends(get_db),
):
    company = verify_company_email(db, data.token)

    return CompanyEmailVerificationResponse(
        company_id=company.company_id,
        approval_status=company.approval_status,
        email_verified_at=company.email_verified_at,
        message="Company email verified. Your registration is pending Super Admin approval.",
    )


@router.post(
    "/resend-verification",
    response_model=GenericMessageResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def resend_verification(
    data: CompanyVerificationResendRequest,
    db: Session = Depends(get_db),
):
    raw_token = resend_company_verification(
        db,
        data.registration_code,
        str(data.business_email),
    )

    if raw_token:
        company = db.query(Company).filter(
            Company.registration_code == data.registration_code,
            Company.business_email == str(data.business_email).lower(),
        ).first()

        if company:
            send_company_verification_email(company.business_email, raw_token)

    return GenericMessageResponse(message=GENERIC_RESEND_MESSAGE)


# ---------------- PLATFORM SUPER ADMIN ----------------

@platform_router.get("/pending")
def get_pending_companies(db: Session = Depends(get_db)):
    companies = list_pending_companies(db)

    return [
        {
            "company_id": company.company_id,
            "company_name": company.company_name,
            "registration_code": company.registration_code,
            "business_email": company.business_email,
            "email_verified": company.email_verified_at is not None,
            "approval_status": company.approval_status,
            "created_at": company.created_at,
        }
        for company in companies
    ]


@platform_router.get("/{company_id}")
def get_company_details(
    company_id: int,
    db: Session = Depends(get_db),
):
    company = get_company_for_platform_review(db, company_id)

    return {
        "company_id": company.company_id,
        "company_name": company.company_name,
        "registration_code": company.registration_code,
        "business_email": company.business_email,
        "phone": company.phone,
        "address": company.address,
        "email_verified": company.email_verified_at is not None,
        "email_verified_at": company.email_verified_at,
        "approval_status": company.approval_status,
        "created_at": company.created_at,
        "approved_at": company.approved_at,
        "rejection_reason": company.rejection_reason,
    }


@platform_router.post("/{company_id}/approve")
def approve_company_endpoint(
    company_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_platform_super_admin),
):
    company = approve_company(db, company_id, admin)

    return {
        "message": "Company approved successfully.",
        "company_id": company.company_id,
        "approval_status": company.approval_status,
        "approved_by": company.approved_by,
        "approved_at": company.approved_at,
    }


@platform_router.post("/{company_id}/reject")
def reject_company_endpoint(
    company_id: int,
    data: dict,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_platform_super_admin),
):
    reason = data.get("reason", "")

    if not isinstance(reason, str):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Rejection reason must be text.",
        )

    company = reject_company(db, company_id, reason, admin)

    return {
        "message": "Company rejected.",
        "company_id": company.company_id,
        "approval_status": company.approval_status,
        "rejection_reason": company.rejection_reason,
    }
