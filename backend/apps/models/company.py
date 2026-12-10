
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import relationship

from apps.database import Base


class Company(Base):
    __tablename__ = "companies"

    company_id = Column(Integer, primary_key=True)

    company_name = Column(String(150), nullable=False)

    registration_code = Column(
        String(30),
        unique=True,
        nullable=True
    )

    business_email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    email_domain = Column(String(255), nullable=True)

    phone = Column(String(20), nullable=True)

    address = Column(Text, nullable=True)

    approval_status = Column(
        String(20),
        nullable=False,
        server_default="Pending"
    )

    email_verified_at = Column(DateTime, nullable=True)

    approved_by = Column(
         Integer,
         ForeignKey(
            "users.user_id",
             use_alter=True,
             name="companies_approved_by_fkey",
        ),
     nullable=True
    )

    approved_at = Column(DateTime, nullable=True)

    rejection_reason = Column(Text, nullable=True)

    created_at = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )

    # Company employees
    users = relationship(
        "User",
        back_populates="company",
        foreign_keys="User.company_id"
    )

    # Platform administrator who approved the company
    approved_by_user = relationship(
        "User",
        foreign_keys=[approved_by]
    )

    __table_args__ = (
        CheckConstraint(
            "approval_status IN ('Pending', 'Approved', 'Rejected')",
            name="ck_companies_approval_status"
        ),
    )
