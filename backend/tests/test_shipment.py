
import re
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from jose import jwt
import pytest
import secrets
from apps.models.customer import Customer
from apps.models.product import Product
from apps.models.order import Order
from apps.models.courier import Courier
from apps.models.region import Region
from apps.models.shipment import Shipment
from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM


def auth_headers(user):
    token = jwt.encode(
        {
            "sub": str(user.user_id),
            "company_id": user.company_id,
            "role": "Admin",
            "scope": "company",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )
    return {"Authorization": f"Bearer {token}"}


def create_customer(db, company_id):
    customer = Customer(
        company_id=company_id,
        customer_name="Shipment Test Customer",
        email="shipment.customer@test.com",
        phone="9876543210",
        address="Hyderabad",
        status="Active",
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def create_product(db, company_id):
    product = Product(
        company_id=company_id,
        product_name="Shipment Test Product",
        category="Electronics",
        sku="SHIP-PROD-001",
        description="Product for shipment tests",
        unit_price=Decimal("500.00"),
        weight=Decimal("1.5"),
        dimensions="10x10x10",
        stock_quantity=100,
        status="Available",
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def create_order(db, auth_test_data, status="Confirmed"):
    user = auth_test_data["company_admin"]
    company_id = user.company_id

    customer = create_customer(db, company_id)
    product = create_product(db, company_id)

    order = Order(
        company_id=company_id,
        customer_id=customer.customer_id,
        product_id=product.product_id,
        quantity=2,
        order_status=status,
        priority="Normal",
        total_amount=Decimal("1000.00"),
        created_by=user.user_id,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def create_courier(db, company_id, status="Active"):
    courier = Courier(
        company_id=company_id,
        courier_name="Test Express",
        contact_person="Test Contact",
        phone="9876543210",
        email="courier@test.com",
        service_type="Standard",
        status=status,
    )
    db.add(courier)
    db.commit()
    db.refresh(courier)
    return courier


def create_region(db_session, company_id, region_name=None):
    region = Region(
        company_id=company_id,
        region_name=region_name or f"Shipment Test Region {secrets.token_hex(4)}",
        zone="South",
    )
    db_session.add(region)
    db_session.commit()
    db_session.refresh(region)
    return region


def create_shipment(client, db, auth_test_data, order=None):
    user = auth_test_data["company_admin"]
    company_id = user.company_id

    if order is None:
        order = create_order(db, auth_test_data)

    courier = create_courier(db, company_id)
    region = create_region(db, company_id)

    response = client.post(
        "/shipments/",
        json={
            "order_id": order.order_id,
            "courier_id": courier.courier_id,
            "region_id": region.region_id,
            "expected_delivery": "2026-12-10",
            "shipping_cost": 100.00,
        },
        headers=auth_headers(user),
    )

    return response, order, courier, region


# ---------------------------------------------------------
# CREATE SHIPMENT TESTS
# ---------------------------------------------------------

def test_create_shipment(client, db_session, auth_test_data):
    response, order, courier, region = create_shipment(
        client, db_session, auth_test_data
    )

    assert response.status_code == 201
    data = response.json()

    assert data["order_id"] == order.order_id
    assert data["courier_id"] == courier.courier_id
    assert data["region_id"] == region.region_id
    assert data["shipment_status"] == "Pending"
    assert data["tracking_number"].startswith(
        f"DPIQ-{auth_test_data['company_admin'].company_id}-"
    )


def test_create_shipment_tracking_number_format(
    client, db_session, auth_test_data
):
    response, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )

    assert response.status_code == 201
    tracking_number = response.json()["tracking_number"]

    assert re.fullmatch(r"DPIQ-\d+-[A-F0-9]{12}", tracking_number)


def test_create_shipment_order_not_found(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]
    company_id = user.company_id

    courier_id = 1
    region_id = 1

    response = client.post(
        "/shipments/",
        json={
            "order_id": 99999,
            "courier_id": courier_id,
            "region_id": region_id,
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Order not found in your company."


def test_create_shipment_order_wrong_status(
    client, db_session, auth_test_data
):
    order = create_order(
        db_session, auth_test_data, status="Pending"
    )
    user = auth_test_data["company_admin"]
    company_id = user.company_id

    courier = create_courier(db_session, company_id)
    region = create_region(db_session, company_id)

    response = client.post(
        "/shipments/",
        json={
            "order_id": order.order_id,
            "courier_id": courier.courier_id,
            "region_id": region.region_id,
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Only confirmed or processing orders can be shipped."
    )


def test_create_shipment_inactive_courier(
    client, db_session, auth_test_data
):
    order = create_order(db_session, auth_test_data)
    user = auth_test_data["company_admin"]
    company_id = user.company_id

    courier = create_courier(
        db_session, company_id, status="Inactive"
    )
    region = create_region(db_session, company_id)

    response = client.post(
        "/shipments/",
        json={
            "order_id": order.order_id,
            "courier_id": courier.courier_id,
            "region_id": region.region_id,
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Active courier not found in your company."
    )


def test_create_shipment_courier_not_found(
    client, db_session, auth_test_data
):
    order = create_order(db_session, auth_test_data)
    user = auth_test_data["company_admin"]
    region = create_region(db_session, user.company_id)

    response = client.post(
        "/shipments/",
        json={
            "order_id": order.order_id,
            "courier_id": 99999,
            "region_id": region.region_id,
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 404


def test_create_shipment_region_not_found(
    client, db_session, auth_test_data
):
    order = create_order(db_session, auth_test_data)
    user = auth_test_data["company_admin"]
    courier = create_courier(db_session, user.company_id)

    response = client.post(
        "/shipments/",
        json={
            "order_id": order.order_id,
            "courier_id": courier.courier_id,
            "region_id": 99999,
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Region not found in your company."
    )


def test_create_duplicate_shipment(
    client, db_session, auth_test_data
):
    first, order, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    assert first.status_code == 201

    user = auth_test_data["company_admin"]
    courier = create_courier(db_session, user.company_id)
    region = create_region(db_session, user.company_id)

    response = client.post(
        "/shipments/",
        json={
            "order_id": order.order_id,
            "courier_id": courier.courier_id,
            "region_id": region.region_id,
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "A shipment already exists for this order."
    )


def test_create_shipment_negative_shipping_cost(
    client, db_session, auth_test_data
):
    order = create_order(db_session, auth_test_data)
    user = auth_test_data["company_admin"]
    courier = create_courier(db_session, user.company_id)
    region = create_region(db_session, user.company_id)

    response = client.post(
        "/shipments/",
        json={
            "order_id": order.order_id,
            "courier_id": courier.courier_id,
            "region_id": region.region_id,
            "shipping_cost": -10,
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 422


def test_create_shipment_zero_order_id(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/shipments/",
        json={
            "order_id": 0,
            "courier_id": 1,
            "region_id": 1,
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# GET SHIPMENTS TESTS
# ---------------------------------------------------------

def test_get_shipments(client, db_session, auth_test_data):
    create_shipment(client, db_session, auth_test_data)

    user = auth_test_data["company_admin"]
    response = client.get(
        "/shipments/",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_get_shipments_search_by_status(
    client, db_session, auth_test_data
):
    create_shipment(client, db_session, auth_test_data)

    user = auth_test_data["company_admin"]
    response = client.get(
        "/shipments/?search=Pending",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert all(
        item["shipment_status"] == "Pending"
        for item in response.json()
    )


def test_get_shipments_search_by_tracking_number(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    tracking_number = created.json()["tracking_number"]

    user = auth_test_data["company_admin"]
    response = client.get(
        f"/shipments/?search={tracking_number}",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_shipments_pagination(
    client, db_session, auth_test_data
):
    create_shipment(client, db_session, auth_test_data)

    user = auth_test_data["company_admin"]
    response = client.get(
        "/shipments/?skip=0&limit=1",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) <= 1


def test_get_shipments_invalid_pagination(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]

    response = client.get(
       "/shipments/?page=0",
        headers=auth_headers(user),
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# GET SHIPMENT BY ID AND TRACKING NUMBER
# ---------------------------------------------------------

def test_get_shipment_by_id(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    response = client.get(
        f"/shipments/{shipment_id}",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["shipment_id"] == shipment_id


def test_get_nonexistent_shipment(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/shipments/99999",
        headers=auth_headers(user),
    )

    assert response.status_code == 404


def test_track_shipment(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    tracking_number = created.json()["tracking_number"]

    user = auth_test_data["company_admin"]
    response = client.get(
        f"/shipments/tracking/{tracking_number}",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["tracking_number"] == tracking_number


def test_track_nonexistent_shipment(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/shipments/tracking/INVALID-TRACKING",
        headers=auth_headers(user),
    )

    assert response.status_code == 404


# ---------------------------------------------------------
# UPDATE SHIPMENT TESTS
# ---------------------------------------------------------

def test_update_shipment_status(
    client, db_session, auth_test_data
):
    created, order, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    response = client.put(
        f"/shipments/{shipment_id}",
        json={"shipment_status": "Dispatched"},
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["shipment_status"] == "Dispatched"
    assert response.json()["dispatch_date"] is not None

    db_session.refresh(order)
    assert order.order_status == "Shipped"


def test_update_shipment_invalid_status(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    response = client.put(
        f"/shipments/{shipment_id}",
        json={"shipment_status": "Unknown Status"},
        headers=auth_headers(user),
    )

    assert response.status_code == 422


def test_update_shipment_delivered_sets_actual_delivery(
    client, db_session, auth_test_data
):
    created, order, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    response = client.put(
        f"/shipments/{shipment_id}",
        json={"shipment_status": "Delivered"},
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["shipment_status"] == "Delivered"
    assert response.json()["actual_delivery"] is not None
    assert response.json()["dispatch_date"] is not None

    db_session.refresh(order)
    assert order.order_status == "Delivered"


def test_update_shipment_delivered_with_actual_date(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    response = client.put(
        f"/shipments/{shipment_id}",
        json={
            "shipment_status": "Delivered",
            "actual_delivery": "2026-11-25",
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["actual_delivery"] == "2026-11-25"


def test_update_shipment_in_transit_sets_dispatch_date(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    response = client.put(
        f"/shipments/{shipment_id}",
        json={"shipment_status": "In Transit"},
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["dispatch_date"] is not None


def test_update_shipment_out_for_delivery(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    response = client.put(
        f"/shipments/{shipment_id}",
        json={"shipment_status": "Out for Delivery"},
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["shipment_status"] == "Out for Delivery"
    assert response.json()["dispatch_date"] is not None


def test_update_shipment_cancelled_updates_order(
    client, db_session, auth_test_data
):
    created, order, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    response = client.put(
        f"/shipments/{shipment_id}",
        json={"shipment_status": "Cancelled"},
        headers=auth_headers(user),
    )

    assert response.status_code == 200

    db_session.refresh(order)
    assert order.order_status == "Cancelled"


def test_update_shipment_courier(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    new_courier = create_courier(
        db_session, user.company_id
    )

    response = client.put(
        f"/shipments/{shipment_id}",
        json={"courier_id": new_courier.courier_id},
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["courier_id"] == new_courier.courier_id


def test_update_shipment_inactive_courier_rejected(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    inactive_courier = create_courier(
        db_session, user.company_id, status="Inactive"
    )

    response = client.put(
        f"/shipments/{shipment_id}",
        json={"courier_id": inactive_courier.courier_id},
        headers=auth_headers(user),
    )

    assert response.status_code == 404


def test_update_shipment_region(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]
    new_region = create_region(db_session, user.company_id)

    response = client.put(
        f"/shipments/{shipment_id}",
        json={"region_id": new_region.region_id},
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["region_id"] == new_region.region_id


def test_update_nonexistent_shipment(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]

    response = client.put(
        "/shipments/99999",
        json={"shipment_status": "Dispatched"},
        headers=auth_headers(user),
    )

    assert response.status_code == 404


def test_delivered_shipment_cannot_be_updated(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]

    delivered = client.put(
        f"/shipments/{shipment_id}",
        json={"shipment_status": "Delivered"},
        headers=auth_headers(user),
    )
    assert delivered.status_code == 200

    response = client.put(
        f"/shipments/{shipment_id}",
        json={"shipping_cost": 150},
        headers=auth_headers(user),
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "This shipment can no longer be updated."
    )


def test_cancelled_shipment_cannot_be_updated(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    user = auth_test_data["company_admin"]

    cancelled = client.put(
        f"/shipments/{shipment_id}",
        json={"shipment_status": "Cancelled"},
        headers=auth_headers(user),
    )
    assert cancelled.status_code == 200

    response = client.put(
        f"/shipments/{shipment_id}",
        json={"shipping_cost": 200},
        headers=auth_headers(user),
    )

    assert response.status_code == 409


# ---------------------------------------------------------
# TENANT ISOLATION TESTS
# ---------------------------------------------------------

def test_shipment_from_another_company_not_accessible(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    shipment_id = created.json()["shipment_id"]

    # Create a second company and its admin using the existing
    # company fixture pattern.
    from apps.models.company import Company
    from apps.models.user import User
    from apps.models.role import Role
    from apps.services.security import hash_password

    second_company = Company(
    company_name="Second Shipment Company",
    registration_code="SHIP-SECOND",
    business_email="second.shipment@test.com",
    approval_status="Approved",
)
    db_session.add(second_company)
    db_session.commit()
    db_session.refresh(second_company)

    admin_role = db_session.query(Role).filter(
        Role.role_name == "Admin"
    ).first()

    second_admin = User(
    company_id=second_company.company_id,
    role_id=admin_role.role_id,
    first_name="Second",
    last_name="Company Admin",
    email="second.shipment.admin@test.com",
    password_hash=hash_password("TestPassword123!"),
    status="Active",
)
    db_session.add(second_admin)
    db_session.commit()
    db_session.refresh(second_admin)

    response = client.get(
        f"/shipments/{shipment_id}",
        headers=auth_headers(second_admin),
    )

    assert response.status_code == 404


def test_tracking_number_is_company_scoped(
    client, db_session, auth_test_data
):
    created, _, _, _ = create_shipment(
        client, db_session, auth_test_data
    )
    tracking_number = created.json()["tracking_number"]

    from apps.models.company import Company
    from apps.models.user import User
    from apps.models.role import Role
    from apps.services.security import hash_password

    second_company = Company(
    company_name="Tracking Test Company",
    registration_code="TRACK-SECOND",
    business_email="tracking.second@test.com",
    approval_status="Approved",
)
    db_session.add(second_company)
    db_session.commit()
    db_session.refresh(second_company)

    admin_role = db_session.query(Role).filter(
        Role.role_name == "Admin"
    ).first()

    second_admin = User(
    company_id=second_company.company_id,
    role_id=admin_role.role_id,
    first_name="Tracking",
    last_name="Admin",
    email="tracking.admin@test.com",
    password_hash=hash_password("TestPassword123!"),
    status="Active",
)
    db_session.add(second_admin)
    db_session.commit()
    db_session.refresh(second_admin)

    response = client.get(
        f"/shipments/tracking/{tracking_number}",
        headers=auth_headers(second_admin),
    )

    assert response.status_code == 404
