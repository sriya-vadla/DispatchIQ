
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    UniqueConstraint,
    func,
)

from apps.database import Base


class WorkflowRule(Base):
    __tablename__ = "workflow_rules"

    rule_id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    rule_name = Column(String(150), nullable=False)
    trigger_event = Column(String(100), nullable=False)
    action = Column(String(255), nullable=False)
    is_active = Column(Boolean, server_default="true")
    created_by = Column(Integer)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "rule_id",
            name="uq_workflow_rules_company_rule"
        ),
        ForeignKeyConstraint(
            ["company_id", "created_by"],
            ["users.company_id", "users.user_id"],
            name="fk_workflow_rules_company_user"
        ),
    )
