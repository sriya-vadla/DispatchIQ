from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator


class CompanyRegistrationRequest(BaseModel):
    company_name: str = Field(min_length=2, max_length=150)
    registration_code: str = Field(min_length=3, max_length=30)
    business_email: EmailStr
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    admin_email: EmailStr
    password: str = Field(min_length=12, max_length=256)

    @field_validator("registration_code")
    @classmethod
    def normalize_registration_code(cls, value: str) -> str:
        normalized = value.strip().upper()
        if not normalized.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Registration code may contain only letters, numbers, hyphens, and underscores.")
        return normalized


class CompanyRegistrationResponse(BaseModel):
    company_id: int
    registration_code: str
    approval_status: str
    email_verified: bool
    message: str


class CompanyEmailVerificationRequest(BaseModel):
    token: str = Field(min_length=20, max_length=512)


class CompanyEmailVerificationResponse(BaseModel):
    company_id: int
    approval_status: str
    email_verified_at: datetime
    message: str


class CompanyVerificationResendRequest(BaseModel):
    registration_code: str = Field(min_length=3, max_length=30)
    business_email: EmailStr

    @field_validator("registration_code")
    @classmethod
    def normalize_registration_code(cls, value: str) -> str:
        return value.strip().upper()


class GenericMessageResponse(BaseModel):
    message: str
