from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func

from apps.database import Base


class CompanyVerificationToken(Base):
    __tablename__ = "company_verification_tokens"

    token_id = Column(Integer, primary_key=True)
    company_id = Column(
        Integer,
        ForeignKey("companies.company_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    token_hash = Column(String(64), nullable=False, unique=True)
    purpose = Column(String(50), nullable=False, server_default="email_verification")
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, server_default=func.now())
