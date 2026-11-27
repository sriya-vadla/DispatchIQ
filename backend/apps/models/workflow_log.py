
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


class WorkflowLog(Base):
    __tablename__ = "workflow_logs"

    log_id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    rule_id = Column(Integer, nullable=False)
    order_id = Column(Integer)

    executed_at = Column(DateTime, server_default=func.now())
    execution_status = Column(String(20))
    remarks = Column(Text)

    __table_args__ = (
        ForeignKeyConstraint(
            ["company_id", "rule_id"],
            ["workflow_rules.company_id", "workflow_rules.rule_id"],
            name="fk_workflow_logs_company_rule"
        ),
        ForeignKeyConstraint(
            ["company_id", "order_id"],
            ["orders.company_id", "orders.order_id"],
            name="fk_workflow_logs_company_order"
        ),
    )
