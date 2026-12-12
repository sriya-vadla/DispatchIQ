
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Date,
    Numeric,
    ForeignKey,
    ForeignKeyConstraint,
    UniqueConstraint,
    CheckConstraint,
    func,
)

from apps.database import Base


class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    customer_id = Column(Integer, nullable=False)
    product_id = Column(Integer, nullable=False)

    quantity = Column(Integer, nullable=False)
    order_date = Column(DateTime, server_default=func.now())
    expected_delivery_date = Column(Date)
    order_status = Column(String(30), server_default="Pending")
    priority = Column(String(20), server_default="Normal")
    total_amount = Column(Numeric(10, 2))

    created_by = Column(Integer)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "order_id",
            name="uq_orders_company_order"
        ),
        ForeignKeyConstraint(
            ["company_id", "customer_id"],
            ["customers.company_id", "customers.customer_id"],
            name="fk_orders_company_customer"
        ),
        ForeignKeyConstraint(
            ["company_id", "product_id"],
            ["products.company_id", "products.product_id"],
            name="fk_orders_company_product"
        ),
        ForeignKeyConstraint(
            ["company_id", "created_by"],
            ["users.company_id", "users.user_id"],
            name="fk_orders_company_user"
        ),
        CheckConstraint(
            "quantity > 0",
            name="ck_orders_quantity_positive",
        ),
        CheckConstraint(
            "order_status IS NULL OR order_status IN "
            "('Pending', 'Confirmed', 'Processing', 'Shipped', 'Delivered', 'Cancelled')",
            name="ck_orders_status",
        ),
        CheckConstraint(
            "priority IS NULL OR priority IN ('Low', 'Normal', 'High', 'Urgent')",
            name="ck_orders_priority",
        ),
    )
