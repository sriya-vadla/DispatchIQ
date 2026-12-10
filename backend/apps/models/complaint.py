
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    func,
)

from apps.database import Base


class CustomerComplaint(Base):
    __tablename__ = "customer_complaints"

    complaint_id = Column(Integer, primary_key=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    customer_id = Column(Integer, nullable=False)
    order_id = Column(Integer)

    complaint_title = Column(String(150))
    complaint_description = Column(Text)
    priority = Column(String(20), server_default="Medium")
    complaint_status = Column(String(20), server_default="Open")
    created_at = Column(DateTime, server_default=func.now())
    resolved_at = Column(DateTime)
    assigned_to = Column(Integer)

    __table_args__ = (
        ForeignKeyConstraint(
            ["company_id", "customer_id"],
            ["customers.company_id", "customers.customer_id"],
            name="fk_complaints_company_customer"
        ),
        ForeignKeyConstraint(
            ["company_id", "order_id"],
            ["orders.company_id", "orders.order_id"],
            name="fk_complaints_company_order"
        ),
        ForeignKeyConstraint(
            ["company_id", "assigned_to"],
            ["users.company_id", "users.user_id"],
            name="fk_complaints_company_user"
        ),
    )
