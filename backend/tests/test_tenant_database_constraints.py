
"""Integration tests for tenant constraints using an isolated in-memory DB."""

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from apps.database import Base
import apps.models  # noqa: F401 - register every table with Base.metadata
from apps.models.company import Company
from apps.models.courier import Courier
from apps.models.customer import Customer
from apps.models.order import Order
from apps.models.product import Product
from apps.models.region import Region
from apps.models.role import Role
from apps.models.shipment import Shipment
from apps.models.user import User
from apps.routes.region import delete_region


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()

    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def seed_company_data(db_session):
    role = Role(role_name="Admin")

    company_a = Company(
        company_name="Company A",
        business_email="company-a@example.test",
        approval_status="Approved",
    )

    company_b = Company(
        company_name="Company B",
        business_email="company-b@example.test",
        approval_status="Approved",
    )

    db_session.add_all([role, company_a, company_b])
    db_session.flush()

    # Company A admin
    admin = User(
        company_id=company_a.company_id,
        first_name="Ava",
        last_name="Admin",
        email="ava@example.test",
        password_hash="not-used-by-this-test",
        role_id=role.role_id,
        status="Active",
    )

    # Company B admin
    admin_b = User(
        company_id=company_b.company_id,
        first_name="Ben",
        last_name="Admin",
        email="ben@example.test",
        password_hash="not-used-by-this-test",
        role_id=role.role_id,
        status="Active",
    )

    customer_a = Customer(
        company_id=company_a.company_id,
        customer_name="Customer A",
        email="customer-a@example.test",
    )

    customer_b = Customer(
        company_id=company_b.company_id,
        customer_name="Customer B",
        email="customer-b@example.test",
    )

    product_a = Product(
        company_id=company_a.company_id,
        product_name="Product A",
        unit_price=10,
    )

    product_b = Product(
        company_id=company_b.company_id,
        product_name="Product B",
        unit_price=20,
    )

    courier_a = Courier(
        company_id=company_a.company_id,
        courier_name="Courier A",
    )

    courier_b = Courier(
        company_id=company_b.company_id,
        courier_name="Courier B",
    )

    region_a = Region(
        company_id=company_a.company_id,
        region_name="Region A",
    )

    region_b = Region(
        company_id=company_b.company_id,
        region_name="Region B",
    )

    db_session.add_all([
        admin,
        admin_b,
        customer_a,
        customer_b,
        product_a,
        product_b,
        courier_a,
        courier_b,
        region_a,
        region_b,
    ])

    db_session.commit()

    return {
        "admin": admin,
        "admin_b": admin_b,
        "company_a": company_a,
        "company_b": company_b,
        "customer_a": customer_a,
        "customer_b": customer_b,
        "product_a": product_a,
        "product_b": product_b,
        "courier_a": courier_a,
        "courier_b": courier_b,
        "region_a": region_a,
        "region_b": region_b,
    }


def test_composite_order_foreign_key_rejects_another_company_customer(
    db_session,
):
    data = seed_company_data(db_session)

    db_session.add(
        Order(
            company_id=data["company_a"].company_id,
            customer_id=data["customer_b"].customer_id,
            product_id=data["product_a"].product_id,
            quantity=1,
            created_by=data["admin"].user_id,
        )
    )

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()


def test_region_with_shipment_cannot_be_deleted(db_session):
    data = seed_company_data(db_session)

    order = Order(
        company_id=data["company_a"].company_id,
        customer_id=data["customer_a"].customer_id,
        product_id=data["product_a"].product_id,
        quantity=1,
        created_by=data["admin"].user_id,
    )

    db_session.add(order)
    db_session.flush()

    db_session.add(
        Shipment(
            company_id=data["company_a"].company_id,
            order_id=order.order_id,
            courier_id=data["courier_a"].courier_id,
            region_id=data["region_a"].region_id,
            tracking_number="DPIQ-TEST-001",
        )
    )

    db_session.commit()

    with pytest.raises(HTTPException) as error:
        delete_region(
            region_id=data["region_a"].region_id,
            db=db_session,
            current_user=data["admin"],
        )

    assert error.value.status_code == 409
    assert error.value.detail == (
        "Region cannot be deleted while shipments reference it."
    )

    assert (
        db_session.get(Region, data["region_a"].region_id) is not None
    )


def test_shipment_rejects_another_company_courier(db_session):
    data = seed_company_data(db_session)

    order = Order(
        company_id=data["company_a"].company_id,
        customer_id=data["customer_a"].customer_id,
        product_id=data["product_a"].product_id,
        quantity=1,
        created_by=data["admin"].user_id,
    )

    db_session.add(order)
    db_session.flush()

    db_session.add(
        Shipment(
            company_id=data["company_a"].company_id,
            order_id=order.order_id,
            courier_id=data["courier_b"].courier_id,
            region_id=data["region_a"].region_id,
            tracking_number="DPIQ-TEST-002",
        )
    )

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()


def test_shipment_rejects_another_company_region(db_session):
    data = seed_company_data(db_session)

    order = Order(
        company_id=data["company_a"].company_id,
        customer_id=data["customer_a"].customer_id,
        product_id=data["product_a"].product_id,
        quantity=1,
        created_by=data["admin"].user_id,
    )

    db_session.add(order)
    db_session.flush()

    db_session.add(
        Shipment(
            company_id=data["company_a"].company_id,
            order_id=order.order_id,
            courier_id=data["courier_a"].courier_id,
            region_id=data["region_b"].region_id,
            tracking_number="DPIQ-TEST-003",
        )
    )

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()


def test_shipment_rejects_another_company_order(db_session):
    data = seed_company_data(db_session)

    # Create a valid order belonging to Company B.
    order_b = Order(
        company_id=data["company_b"].company_id,
        customer_id=data["customer_b"].customer_id,
        product_id=data["product_b"].product_id,
        quantity=1,
        created_by=data["admin_b"].user_id,
    )

    db_session.add(order_b)
    db_session.flush()

    # Company A attempts to create a shipment using Company B's order.
    db_session.add(
        Shipment(
            company_id=data["company_a"].company_id,
            order_id=order_b.order_id,
            courier_id=data["courier_a"].courier_id,
            region_id=data["region_a"].region_id,
            tracking_number="DPIQ-TEST-004",
        )
    )

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()
