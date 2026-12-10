
"""add company ownership to users

Revision ID: 00814a42f66a
Revises: 966bb65052de
"""

from alembic import op
import sqlalchemy as sa

revision = "00814a42f66a"
down_revision = "966bb65052de"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Add nullable company_id to existing users.
    op.add_column(
        "users",
        sa.Column("company_id", sa.Integer(), nullable=True)
    )

    # 2. Create the foreign key.
    op.create_foreign_key(
        "fk_users_company_id_companies",
        "users",
        "companies",
        ["company_id"],
        ["company_id"]
    )

    # 3. Assign existing users to the legacy Acme company.
    op.execute(
        """
        UPDATE users
        SET company_id = 1
        WHERE company_id IS NULL
        """
    )

    # 4. Add an index for company-based queries.
    op.create_index(
        "ix_users_company_id",
        "users",
        ["company_id"],
        unique=False
    )


def downgrade() -> None:
    op.drop_index("ix_users_company_id", table_name="users")

    op.drop_constraint(
        "fk_users_company_id_companies",
        "users",
        type_="foreignkey"
    )

    op.drop_column("users", "company_id")
