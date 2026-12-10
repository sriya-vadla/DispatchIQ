"""add platform onboarding support

Revision ID: 4f6c9d07a2b1
Revises: 00e8011117c3
"""

from alembic import op
import sqlalchemy as sa


revision = "4f6c9d07a2b1"
down_revision = "00e8011117c3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO roles (role_name, description)
        SELECT 'Super Admin', 'Platform-wide DispatchIQ administrator'
        WHERE NOT EXISTS (
            SELECT 1 FROM roles WHERE role_name = 'Super Admin'
        )
        """
    )

    op.create_table(
        "company_verification_tokens",
        sa.Column("token_id", sa.Integer(), nullable=False),
        sa.Column("company_id", sa.Integer(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("purpose", sa.String(length=50), server_default="email_verification", nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("used_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.company_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("token_id"),
        sa.UniqueConstraint("token_hash", name="uq_company_verification_tokens_hash"),
    )
    op.create_index(
        "ix_company_verification_tokens_company_id",
        "company_verification_tokens",
        ["company_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_company_verification_tokens_company_id",
        table_name="company_verification_tokens",
    )
    op.drop_table("company_verification_tokens")

    # Keep the Super Admin role.
    # It may have existed before this migration or may be in use.