
"""add company ownership to activity and workflow tables

Revision ID: 087815f36626
Revises: 978ecdb94be7
"""

from alembic import op
import sqlalchemy as sa

revision = "087815f36626"
down_revision = "978ecdb94be7"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Add nullable columns first.
    tables = [
        "customer_complaints",
        "customer_feedback",
        "employee_activity",
        "workflow_rules",
        "workflow_logs",
        "import_history",
    ]

    for table in tables:
        op.add_column(
            table,
            sa.Column("company_id", sa.Integer(), nullable=True)
        )

    # Audit logs can contain platform-wide actions.
    op.add_column(
        "audit_logs",
        sa.Column("company_id", sa.Integer(), nullable=True)
    )

    # 2. Create explicitly named company foreign keys.
    for table in tables + ["audit_logs"]:
        op.create_foreign_key(
            f"fk_{table}_company_id_companies",
            table,
            "companies",
            ["company_id"],
            ["company_id"],
        )

    # 3. Backfill existing company-owned records to Acme.
    for table in tables:
        op.execute(
            sa.text(
                f"UPDATE {table} SET company_id = 1 "
                "WHERE company_id IS NULL"
            )
        )

    # 4. Check for unassigned records.
    for table in tables:
        op.execute(
            sa.text(
                f"""
                DO $$
                BEGIN
                    IF EXISTS (
                        SELECT 1 FROM {table}
                        WHERE company_id IS NULL
                    ) THEN
                        RAISE EXCEPTION
                            'Unassigned company_id in {table}';
                    END IF;
                END $$;
                """
            )
        )

    # 5. Make company ownership mandatory for tenant tables.
    for table in tables:
        op.alter_column(
            table,
            "company_id",
            existing_type=sa.Integer(),
            nullable=False,
        )

    # 6. Add indexes.
    for table in tables + ["audit_logs"]:
        op.create_index(
            f"ix_{table}_company_id",
            table,
            ["company_id"],
            unique=False,
        )


def downgrade() -> None:
    tables = [
        "customer_complaints",
        "customer_feedback",
        "employee_activity",
        "workflow_rules",
        "workflow_logs",
        "import_history",
        "audit_logs",
    ]

    for table in reversed(tables):
        op.drop_index(
            f"ix_{table}_company_id",
            table_name=table,
        )

        op.drop_constraint(
            f"fk_{table}_company_id_companies",
            table,
            type_="foreignkey",
        )

        op.drop_column(table, "company_id")
