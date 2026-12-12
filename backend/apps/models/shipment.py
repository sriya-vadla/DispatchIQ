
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


class Shipment(Base):
    __tablename__ = "shipments"

    shipment_id = Column(Integer, primary_key=True)

    company_id = Column(
        Integer,
        ForeignKey("companies.company_id"),
        nullable=False,
        index=True
    )

    order_id = Column(Integer, nullable=False)
    courier_id = Column(Integer, nullable=False)
    region_id = Column(Integer, nullable=False)

    tracking_number = Column(String(100))
    dispatch_date = Column(DateTime)
    expected_delivery = Column(Date)
    actual_delivery = Column(Date)
    shipment_status = Column(String(30), server_default="Pending")
    shipping_cost = Column(Numeric(10, 2))
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "tracking_number",
            name="uq_shipments_company_tracking"
        ),
        UniqueConstraint(
            "company_id",
            "order_id",
            name="uq_shipments_company_order",
        ),
        ForeignKeyConstraint(
            ["company_id", "order_id"],
            ["orders.company_id", "orders.order_id"],
            name="fk_shipments_company_order"
        ),
        ForeignKeyConstraint(
            ["company_id", "courier_id"],
            ["couriers.company_id", "couriers.courier_id"],
            name="fk_shipments_company_courier"
        ),
        ForeignKeyConstraint(
            ["company_id", "region_id"],
            ["regions.company_id", "regions.region_id"],
            name="fk_shipments_company_region"
        ),
        CheckConstraint(
            "shipping_cost IS NULL OR shipping_cost >= 0",
            name="ck_shipments_shipping_cost_nonnegative",
        ),
        CheckConstraint(
            "shipment_status IS NULL OR shipment_status IN "
            "('Pending', 'Dispatched', 'In Transit', 'Out for Delivery', "
            "'Delivered', 'Failed', 'Returned', 'Cancelled')",
            name="ck_shipments_status",
        ),
    )
