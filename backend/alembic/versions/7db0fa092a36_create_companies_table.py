"""create companies table

Revision ID: 7db0fa092a36
Revises: 6607abbc2171
Create Date: 2026-11-03 23:42:10.958309

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '7db0fa092a36'
down_revision: Union[str, Sequence[str], None] = '6607abbc2171'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    op.create_table(
        "companies",
        sa.Column("company_id", sa.Integer(), nullable=False),
        sa.Column("company_name", sa.String(length=150), nullable=False),
        sa.Column("registration_code", sa.String(length=30), nullable=True),
        sa.Column("business_email", sa.String(length=255), nullable=False),
        sa.Column("email_domain", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column(
            "approval_status",
            sa.String(length=20),
            server_default="Pending",
            nullable=False,
        ),
        sa.Column("email_verified_at", sa.DateTime(), nullable=True),
        sa.Column("approved_by", sa.Integer(), nullable=True),
        sa.Column("approved_at", sa.DateTime(), nullable=True),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "approval_status IN ('Pending', 'Approved', 'Rejected')",
            name="ck_companies_approval_status",
        ),
        sa.ForeignKeyConstraint(
            ["approved_by"],
            ["users.user_id"],
        ),
        sa.PrimaryKeyConstraint("company_id"),
        sa.UniqueConstraint("registration_code"),
    )

    op.create_index(
        "ix_companies_business_email",
        "companies",
        ["business_email"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_companies_business_email",
        table_name="companies",
    )

    op.drop_table("companies")
