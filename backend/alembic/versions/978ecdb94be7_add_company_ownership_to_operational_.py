
"""add company ownership to operational tables

Revision ID: 978ecdb94be7
Revises: 00814a42f66a
"""

from alembic import op
import sqlalchemy as sa

revision = "978ecdb94be7"
down_revision = "00814a42f66a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Add nullable company_id columns temporarily.
    tables = [
        "customers",
        "products",
        "orders",
        "shipments",
        "couriers",
        "regions",
    ]

    for table in tables:
        op.add_column(
            table,
            sa.Column("company_id", sa.Integer(), nullable=True)
        )

    # 2. Add explicitly named foreign keys.
    for table in tables:
        op.create_foreign_key(
            f"fk_{table}_company_id_companies",
            table,
            "companies",
            ["company_id"],
            ["company_id"],
        )

    # 3. Assign existing operational records to Acme.
    # This is safe even though the six tables currently contain zero rows.
    for table in tables:
        op.execute(
            sa.text(
                f"UPDATE {table} SET company_id = 1 "
                "WHERE company_id IS NULL"
            )
        )

    # 4. Ensure no records remain unassigned.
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
                            'Unassigned company_id found in {table}';
                    END IF;
                END $$;
                """
            )
        )

    # 5. Make company ownership mandatory.
    for table in tables:
        op.alter_column(
            table,
            "company_id",
            existing_type=sa.Integer(),
            nullable=False,
        )

    # 6. Add indexes for tenant-based queries.
    for table in tables:
        op.create_index(
            f"ix_{table}_company_id",
            table,
            ["company_id"],
            unique=False,
        )

    # 7. Replace global uniqueness with company-specific uniqueness.

    op.drop_constraint(
        "customers_email_key",
        "customers",
        type_="unique",
    )
    op.create_unique_constraint(
        "uq_customers_company_email",
        "customers",
        ["company_id", "email"],
    )

    op.drop_constraint(
        "products_sku_key",
        "products",
        type_="unique",
    )
    op.create_unique_constraint(
        "uq_products_company_sku",
        "products",
        ["company_id", "sku"],
    )

    op.drop_constraint(
        "regions_region_name_key",
        "regions",
        type_="unique",
    )
    op.create_unique_constraint(
        "uq_regions_company_name",
        "regions",
        ["company_id", "region_name"],
    )

    op.drop_constraint(
        "shipments_tracking_number_key",
        "shipments",
        type_="unique",
    )
    op.create_unique_constraint(
        "uq_shipments_company_tracking",
        "shipments",
        ["company_id", "tracking_number"],
    )


def downgrade() -> None:
    # Restore the original global uniqueness rules.
    # This can fail if different companies have created duplicate
    # values since the upgrade.

    op.drop_constraint(
        "uq_shipments_company_tracking",
        "shipments",
        type_="unique",
    )
    op.create_unique_constraint(
        "shipments_tracking_number_key",
        "shipments",
        ["tracking_number"],
    )

    op.drop_constraint(
        "uq_regions_company_name",
        "regions",
        type_="unique",
    )
    op.create_unique_constraint(
        "regions_region_name_key",
        "regions",
        ["region_name"],
    )

    op.drop_constraint(
        "uq_products_company_sku",
        "products",
        type_="unique",
    )
    op.create_unique_constraint(
        "products_sku_key",
        "products",
        ["sku"],
    )

    op.drop_constraint(
        "uq_customers_company_email",
        "customers",
        type_="unique",
    )
    op.create_unique_constraint(
        "customers_email_key",
        "customers",
        ["email"],
    )

    tables = [
        "customers",
        "products",
        "orders",
        "shipments",
        "couriers",
        "regions",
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
