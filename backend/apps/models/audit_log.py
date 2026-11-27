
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


class AuditLog(Base):
    __tablename__ = "audit_logs"

    audit_id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=True,
        index=True
    )

    user_id = Column(Integer, nullable=False)

    action = Column(String(100), nullable=False)
    module = Column(String(100), nullable=False)
    description = Column(Text)
    action_time = Column(DateTime, server_default=func.now())
    ip_address = Column(String(50))

    __table_args__ = (
        ForeignKeyConstraint(
            ["company_id", "user_id"],
            ["users.company_id", "users.user_id"],
            name="fk_audit_logs_company_user"
        ),
    )
