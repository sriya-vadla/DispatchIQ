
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


class EmployeeActivity(Base):
    __tablename__ = "employee_activity"

    activity_id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    user_id = Column(Integer, nullable=False)

    activity_type = Column(String(100), nullable=False)
    description = Column(Text)
    related_order_id = Column(Integer)
    activity_time = Column(DateTime, server_default=func.now())
    status = Column(String(20), server_default="Completed")

    __table_args__ = (
        ForeignKeyConstraint(
            ["company_id", "user_id"],
            ["users.company_id", "users.user_id"],
            name="fk_employee_activity_company_user"
        ),
        ForeignKeyConstraint(
            ["company_id", "related_order_id"],
            ["orders.company_id", "orders.order_id"],
            name="fk_employee_activity_company_order"
        ),
    )
