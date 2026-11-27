
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    CheckConstraint,
    func,
)

from apps.database import Base


class CustomerFeedback(Base):
    __tablename__ = "customer_feedback"

    feedback_id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    customer_id = Column(Integer, nullable=False)
    order_id = Column(Integer)

    rating = Column(Integer)
    feedback_text = Column(Text)
    feedback_date = Column(DateTime, server_default=func.now())
    status = Column(String(20), server_default="Open")

    __table_args__ = (
        CheckConstraint(
            "rating >= 1 AND rating <= 5",
            name="customer_feedback_rating_check"
        ),
        ForeignKeyConstraint(
            ["company_id", "customer_id"],
            ["customers.company_id", "customers.customer_id"],
            name="fk_feedback_company_customer"
        ),
        ForeignKeyConstraint(
            ["company_id", "order_id"],
            ["orders.company_id", "orders.order_id"],
            name="fk_feedback_company_order"
        ),
    )
