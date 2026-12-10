
from unittest.mock import MagicMock

from fastapi import HTTPException

from apps.routes.customer import get_customer
from apps.routes.product import get_product
from apps.routes.order import get_company_order
from apps.routes.shipment import (
    get_company_shipment,
    track_shipment,
)


# ==================================================
# REUSABLE MOCK OBJECTS
# ==================================================

def create_mock_db():
    return MagicMock()


def create_mock_user(company_id):
    user = MagicMock()
    user.company_id = company_id
    return user


# ==================================================
# CUSTOMER TENANT ISOLATION
# ==================================================

def test_customer_from_another_company_is_not_accessible():
    db = create_mock_db()
    user = create_mock_user(company_id=1)

    db.query.return_value.filter.return_value.first.return_value = None

    try:
        get_customer(
            customer_id=999,
            db=db,
            current_user=user
        )
        assert False, "Expected customer not found"

    except HTTPException as error:
        assert error.status_code == 404
        assert error.detail == "Customer not found."

    filters = db.query.return_value.filter.call_args.args

    assert len(filters) == 2
    assert filters[0].left.name == "customer_id"
    assert filters[1].left.name == "company_id"


# ==================================================
# PRODUCT TENANT ISOLATION
# ==================================================

def test_product_from_another_company_is_not_accessible():
    db = create_mock_db()
    user = create_mock_user(company_id=1)

    db.query.return_value.filter.return_value.first.return_value = None

    try:
        get_product(
            product_id=999,
            db=db,
            current_user=user
        )
        assert False, "Expected product not found"

    except HTTPException as error:
        assert error.status_code == 404
        assert error.detail == "Product not found"

    filters = db.query.return_value.filter.call_args.args

    assert len(filters) == 2
    assert filters[0].left.name == "product_id"
    assert filters[1].left.name == "company_id"


# ==================================================
# ORDER TENANT ISOLATION
# ==================================================

def test_order_from_another_company_is_not_accessible():
    db = create_mock_db()
    user = create_mock_user(company_id=1)

    db.query.return_value.filter.return_value.first.return_value = None

    try:
        get_company_order(
            db=db,
            order_id=999,
            company_id=user.company_id
        )
        assert False, "Expected order not found"

    except HTTPException as error:
        assert error.status_code == 404
        assert error.detail == "Order not found."

    filters = db.query.return_value.filter.call_args.args

    assert len(filters) == 2
    assert filters[0].left.name == "order_id"
    assert filters[1].left.name == "company_id"


# ==================================================
# SHIPMENT ID TENANT ISOLATION
# ==================================================

def test_shipment_from_another_company_is_not_accessible():
    db = create_mock_db()
    user = create_mock_user(company_id=1)

    db.query.return_value.filter.return_value.first.return_value = None

    try:
        get_company_shipment(
            db=db,
            shipment_id=999,
            company_id=user.company_id
        )
        assert False, "Expected shipment not found"

    except HTTPException as error:
        assert error.status_code == 404
        assert error.detail == "Shipment not found."

    filters = db.query.return_value.filter.call_args.args

    assert len(filters) == 2
    assert filters[0].left.name == "shipment_id"
    assert filters[1].left.name == "company_id"


# ==================================================
# SHIPMENT TRACKING NUMBER TENANT ISOLATION
# ==================================================

def test_tracking_number_is_company_scoped():
    db = create_mock_db()
    user = create_mock_user(company_id=1)

    db.query.return_value.filter.return_value.first.return_value = None

    try:
        track_shipment(
            tracking_number="DPIQ-2-ABC123",
            db=db,
            current_user=user
        )
        assert False, "Expected shipment not found"

    except HTTPException as error:
        assert error.status_code == 404
        assert error.detail == "Shipment not found."

    filters = db.query.return_value.filter.call_args.args

    assert len(filters) == 2
    assert filters[0].left.name == "tracking_number"
    assert filters[1].left.name == "company_id"
