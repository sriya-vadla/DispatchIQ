
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func,
)

from apps.database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    customer_name = Column(String(100), nullable=False)
    company_name = Column(String(150))
    email = Column(String(255), nullable=False)
    phone = Column(String(20))
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    customer_type = Column(String(30))
    status = Column(String(20), server_default="Active")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "email",
            name="uq_customers_company_email"
        ),
        UniqueConstraint(
            "company_id",
            "customer_id",
            name="uq_customers_company_customer"
        ),
    )
