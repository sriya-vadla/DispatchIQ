"""add operational integrity constraints

Revision ID: c21e4a8f9b37
Revises: b9e2a1c7d4f8
"""

from alembic import op


revision = "c21e4a8f9b37"
down_revision = "b9e2a1c7d4f8"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_shipments_company_order",
        "shipments",
        ["company_id", "order_id"],
    )
    op.create_check_constraint(
        "ck_orders_quantity_positive",
        "orders",
        "quantity > 0",
    )
    op.create_check_constraint(
        "ck_orders_status",
        "orders",
        "order_status IS NULL OR order_status IN "
        "('Pending', 'Confirmed', 'Processing', 'Shipped', 'Delivered', 'Cancelled')",
    )
    op.create_check_constraint(
        "ck_orders_priority",
        "orders",
        "priority IS NULL OR priority IN ('Low', 'Normal', 'High', 'Urgent')",
    )
    op.create_check_constraint(
        "ck_shipments_shipping_cost_nonnegative",
        "shipments",
        "shipping_cost IS NULL OR shipping_cost >= 0",
    )
    op.create_check_constraint(
        "ck_shipments_status",
        "shipments",
        "shipment_status IS NULL OR shipment_status IN "
        "('Pending', 'Dispatched', 'In Transit', 'Out for Delivery', "
        "'Delivered', 'Failed', 'Returned', 'Cancelled')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_shipments_status", "shipments", type_="check")
    op.drop_constraint(
        "ck_shipments_shipping_cost_nonnegative",
        "shipments",
        type_="check",
    )
    op.drop_constraint("ck_orders_priority", "orders", type_="check")
    op.drop_constraint("ck_orders_status", "orders", type_="check")
    op.drop_constraint("ck_orders_quantity_positive", "orders", type_="check")
    op.drop_constraint(
        "uq_shipments_company_order",
        "shipments",
        type_="unique",
    )
