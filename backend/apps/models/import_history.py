
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    func,
)

from apps.database import Base


class ImportHistory(Base):
    __tablename__ = "import_history"

    import_id = Column(Integer, primary_key=True, index=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    file_name = Column(String(255))
    imported_by = Column(Integer)
    records_imported = Column(Integer)
    import_status = Column(String(20))
    imported_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        ForeignKeyConstraint(
            ["company_id", "imported_by"],
            ["users.company_id", "users.user_id"],
            name="fk_import_history_company_user"
        ),
    )
