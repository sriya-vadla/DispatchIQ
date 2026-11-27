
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
from sqlalchemy.orm import relationship

from apps.database import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=True,
        index=True
    )

    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    phone = Column(String(20), nullable=True)

    role_id = Column(
        Integer,
        ForeignKey("roles.role_id"),
        nullable=False
    )

    department = Column(String(50), nullable=True)
    status = Column(String(20), server_default="Active")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now())

    company = relationship(
        "Company",
        back_populates="users",
        foreign_keys=[company_id]
    )

    role = relationship("Role", back_populates="users")

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "user_id",
            name="uq_users_company_user"
        ),
    )
