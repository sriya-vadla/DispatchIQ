"""add company scoped composite foreign keys

Revision ID: 00e8011117c3
Revises: 087815f36626
"""

from typing import Sequence, Union

from alembic import op

revision: str = "00e8011117c3"
down_revision: Union[str, Sequence[str], None] = "087815f36626"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create all composite unique constraints first.
    op.create_unique_constraint(
        "uq_users_company_user", "users", ["company_id", "user_id"]
    )
    op.create_unique_constraint(
        "uq_customers_company_customer", "customers",
        ["company_id", "customer_id"]
    )
    op.create_unique_constraint(
        "uq_products_company_product", "products",
        ["company_id", "product_id"]
    )
    op.create_unique_constraint(
        "uq_orders_company_order", "orders", ["company_id", "order_id"]
    )
    op.create_unique_constraint(
        "uq_couriers_company_courier", "couriers",
        ["company_id", "courier_id"]
    )
    op.create_unique_constraint(
        "uq_regions_company_region", "regions",
        ["company_id", "region_id"]
    )
    op.create_unique_constraint(
        "uq_workflow_rules_company_rule", "workflow_rules",
        ["company_id", "rule_id"]
    )

    # 2. Drop the old individual foreign keys.
    old_foreign_keys = [
        ("audit_logs", "fk_audit_user"),

        ("customer_complaints", "fk_complaint_customer"),
        ("customer_complaints", "fk_complaint_order"),
        ("customer_complaints", "fk_complaint_user"),

        ("customer_feedback", "fk_feedback_customer"),
        ("customer_feedback", "fk_feedback_order"),

        ("employee_activity", "fk_activity_order"),
        ("employee_activity", "fk_activity_user"),

        ("import_history", "fk_import_user"),

        ("orders", "fk_order_customer"),
        ("orders", "fk_order_product"),
        ("orders", "fk_order_user"),

        ("shipments", "fk_shipment_courier"),
        ("shipments", "fk_shipment_order"),
        ("shipments", "fk_shipment_region"),

        ("workflow_logs", "fk_log_order"),
        ("workflow_logs", "fk_log_rule"),

        ("workflow_rules", "fk_rule_user"),
    ]

    for table_name, constraint_name in old_foreign_keys:
        op.drop_constraint(
            constraint_name, table_name, type_="foreignkey"
        )

    # 3. Add company-scoped composite foreign keys.

    # Audit logs -> users
    op.create_foreign_key(
        "fk_audit_logs_company_user",
        "audit_logs", "users",
        ["company_id", "user_id"],
        ["company_id", "user_id"]
    )

    # Customer complaints
    op.create_foreign_key(
        "fk_complaints_company_customer",
        "customer_complaints", "customers",
        ["company_id", "customer_id"],
        ["company_id", "customer_id"]
    )
    op.create_foreign_key(
        "fk_complaints_company_user",
        "customer_complaints", "users",
        ["company_id", "assigned_to"],
        ["company_id", "user_id"]
    )
    op.create_foreign_key(
        "fk_complaints_company_order",
        "customer_complaints", "orders",
        ["company_id", "order_id"],
        ["company_id", "order_id"]
    )

    # Customer feedback
    op.create_foreign_key(
        "fk_feedback_company_order",
        "customer_feedback", "orders",
        ["company_id", "order_id"],
        ["company_id", "order_id"]
    )
    op.create_foreign_key(
        "fk_feedback_company_customer",
        "customer_feedback", "customers",
        ["company_id", "customer_id"],
        ["company_id", "customer_id"]
    )

    # Employee activity
    op.create_foreign_key(
        "fk_employee_activity_company_user",
        "employee_activity", "users",
        ["company_id", "user_id"],
        ["company_id", "user_id"]
    )
    op.create_foreign_key(
        "fk_employee_activity_company_order",
        "employee_activity", "orders",
        ["company_id", "related_order_id"],
        ["company_id", "order_id"]
    )

    # Import history
    op.create_foreign_key(
        "fk_import_history_company_user",
        "import_history", "users",
        ["company_id", "imported_by"],
        ["company_id", "user_id"]
    )

    # Orders
    op.create_foreign_key(
        "fk_orders_company_user",
        "orders", "users",
        ["company_id", "created_by"],
        ["company_id", "user_id"]
    )
    op.create_foreign_key(
        "fk_orders_company_customer",
        "orders", "customers",
        ["company_id", "customer_id"],
        ["company_id", "customer_id"]
    )
    op.create_foreign_key(
        "fk_orders_company_product",
        "orders", "products",
        ["company_id", "product_id"],
        ["company_id", "product_id"]
    )

    # Shipments
    op.create_foreign_key(
        "fk_shipments_company_courier",
        "shipments", "couriers",
        ["company_id", "courier_id"],
        ["company_id", "courier_id"]
    )
    op.create_foreign_key(
        "fk_shipments_company_order",
        "shipments", "orders",
        ["company_id", "order_id"],
        ["company_id", "order_id"]
    )
    op.create_foreign_key(
        "fk_shipments_company_region",
        "shipments", "regions",
        ["company_id", "region_id"],
        ["company_id", "region_id"]
    )

    # Workflow logs
    op.create_foreign_key(
        "fk_workflow_logs_company_rule",
        "workflow_logs", "workflow_rules",
        ["company_id", "rule_id"],
        ["company_id", "rule_id"]
    )
    op.create_foreign_key(
        "fk_workflow_logs_company_order",
        "workflow_logs", "orders",
        ["company_id", "order_id"],
        ["company_id", "order_id"]
    )

    # Workflow rules
    op.create_foreign_key(
        "fk_workflow_rules_company_user",
        "workflow_rules", "users",
        ["company_id", "created_by"],
        ["company_id", "user_id"]
    )


def downgrade() -> None:
    # 1. Remove all composite foreign keys.
    new_foreign_keys = [
        ("audit_logs", "fk_audit_logs_company_user"),

        ("customer_complaints", "fk_complaints_company_customer"),
        ("customer_complaints", "fk_complaints_company_user"),
        ("customer_complaints", "fk_complaints_company_order"),

        ("customer_feedback", "fk_feedback_company_order"),
        ("customer_feedback", "fk_feedback_company_customer"),

        ("employee_activity", "fk_employee_activity_company_user"),
        ("employee_activity", "fk_employee_activity_company_order"),

        ("import_history", "fk_import_history_company_user"),

        ("orders", "fk_orders_company_user"),
        ("orders", "fk_orders_company_customer"),
        ("orders", "fk_orders_company_product"),

        ("shipments", "fk_shipments_company_courier"),
        ("shipments", "fk_shipments_company_order"),
        ("shipments", "fk_shipments_company_region"),

        ("workflow_logs", "fk_workflow_logs_company_rule"),
        ("workflow_logs", "fk_workflow_logs_company_order"),

        ("workflow_rules", "fk_workflow_rules_company_user"),
    ]

    for table_name, constraint_name in new_foreign_keys:
        op.drop_constraint(
            constraint_name, table_name, type_="foreignkey"
        )

    # 2. Restore the original individual foreign keys.
    old_foreign_keys = [
        ("fk_audit_user", "audit_logs", "users",
         ["user_id"], ["user_id"]),

        ("fk_complaint_customer", "customer_complaints", "customers",
         ["customer_id"], ["customer_id"]),
        ("fk_complaint_order", "customer_complaints", "orders",
         ["order_id"], ["order_id"]),
        ("fk_complaint_user", "customer_complaints", "users",
         ["assigned_to"], ["user_id"]),

        ("fk_feedback_customer", "customer_feedback", "customers",
         ["customer_id"], ["customer_id"]),
        ("fk_feedback_order", "customer_feedback", "orders",
         ["order_id"], ["order_id"]),

        ("fk_activity_order", "employee_activity", "orders",
         ["related_order_id"], ["order_id"]),
        ("fk_activity_user", "employee_activity", "users",
         ["user_id"], ["user_id"]),

        ("fk_import_user", "import_history", "users",
         ["imported_by"], ["user_id"]),

        ("fk_order_customer", "orders", "customers",
         ["customer_id"], ["customer_id"]),
        ("fk_order_product", "orders", "products",
         ["product_id"], ["product_id"]),
        ("fk_order_user", "orders", "users",
         ["created_by"], ["user_id"]),

        ("fk_shipment_courier", "shipments", "couriers",
         ["courier_id"], ["courier_id"]),
        ("fk_shipment_order", "shipments", "orders",
         ["order_id"], ["order_id"]),
        ("fk_shipment_region", "shipments", "regions",
         ["region_id"], ["region_id"]),

        ("fk_log_order", "workflow_logs", "orders",
         ["order_id"], ["order_id"]),
        ("fk_log_rule", "workflow_logs", "workflow_rules",
         ["rule_id"], ["rule_id"]),

        ("fk_rule_user", "workflow_rules", "users",
         ["created_by"], ["user_id"]),
    ]

    for name, source, target, local_cols, remote_cols in old_foreign_keys:
        op.create_foreign_key(
            name, source, target, local_cols, remote_cols
        )

    # 3. Remove the composite unique constraints.
    op.drop_constraint(
        "uq_workflow_rules_company_rule", "workflow_rules", type_="unique"
    )
    op.drop_constraint(
        "uq_regions_company_region", "regions", type_="unique"
    )
    op.drop_constraint(
        "uq_couriers_company_courier", "couriers", type_="unique"
    )
    op.drop_constraint(
        "uq_orders_company_order", "orders", type_="unique"
    )
    op.drop_constraint(
        "uq_products_company_product", "products", type_="unique"
    )
    op.drop_constraint(
        "uq_customers_company_customer", "customers", type_="unique"
    )
    op.drop_constraint(
        "uq_users_company_user", "users", type_="unique"
    )
