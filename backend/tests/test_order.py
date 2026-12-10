
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from jose import jwt

from apps.models.customer import Customer
from apps.models.order import Order
from apps.models.product import Product
from apps.models.company import Company
from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM


def order_headers(user):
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


def create_test_customer(db_session, company_id, email="order_customer@test.com", status="Active"):
    customer = Customer(
        company_id=company_id,
        customer_name="Order Test Customer",
        email=email,
        status=status,
    )
    db_session.add(customer)
    db_session.commit()
    db_session.refresh(customer)
    return customer


def create_test_product(db_session, company_id, sku="ORDER-SKU-001", price=100, status="Available"):
    product = Product(
        company_id=company_id,
        product_name="Order Test Product",
        sku=sku,
        unit_price=price,
        stock_quantity=100,
        status=status,
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)
    return product


def create_order_data(customer_id, product_id, **overrides):
    data = {
        "customer_id": customer_id,
        "product_id": product_id,
        "quantity": 2,
        "priority": "Normal",
    }
    data.update(overrides)
    return data


def create_existing_order(db_session, user, customer, product, status="Pending", quantity=2):
    order = Order(
        company_id=user.company_id,
        customer_id=customer.customer_id,
        product_id=product.product_id,
        quantity=quantity,
        order_status=status,
        priority="Normal",
        total_amount=Decimal(str(product.unit_price)) * quantity,
        created_by=user.user_id,
    )
    db_session.add(order)
    db_session.commit()
    db_session.refresh(order)
    return order


# CREATE ORDER TESTS

def test_create_order(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id, price=150)

    response = client.post(
        "/orders/",
        json=create_order_data(customer.customer_id, product.product_id),
        headers=order_headers(user),
    )

    assert response.status_code == 201
    assert response.json()["customer_id"] == customer.customer_id
    assert response.json()["product_id"] == product.product_id
    assert response.json()["quantity"] == 2
    assert float(response.json()["total_amount"]) == 300.0
    assert response.json()["order_status"] == "Pending"


def test_create_order_with_valid_priority(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    response = client.post(
        "/orders/",
        json=create_order_data(
            customer.customer_id,
            product.product_id,
            priority="Urgent",
        ),
        headers=order_headers(user),
    )

    assert response.status_code == 201
    assert response.json()["priority"] == "Urgent"


def test_create_order_invalid_priority(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    response = client.post(
        "/orders/",
        json=create_order_data(
            customer.customer_id,
            product.product_id,
            priority="Critical",
        ),
        headers=order_headers(user),
    )

    assert response.status_code == 422


def test_create_order_customer_not_found(client, auth_test_data, db_session):
    user = auth_test_data["company_admin"]
    product = create_test_product(db_session, user.company_id)

    response = client.post(
        "/orders/",
        json=create_order_data(99999, product.product_id),
        headers=order_headers(user),
    )

    assert response.status_code == 404


def test_create_order_inactive_customer(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(
        db_session, user.company_id, status="Inactive"
    )
    product = create_test_product(db_session, user.company_id)

    response = client.post(
        "/orders/",
        json=create_order_data(customer.customer_id, product.product_id),
        headers=order_headers(user),
    )

    assert response.status_code == 404


def test_create_order_product_not_found(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)

    response = client.post(
        "/orders/",
        json=create_order_data(customer.customer_id, 99999),
        headers=order_headers(user),
    )

    assert response.status_code == 404


def test_create_order_unavailable_product(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(
        db_session, user.company_id, status="Inactive"
    )

    response = client.post(
        "/orders/",
        json=create_order_data(customer.customer_id, product.product_id),
        headers=order_headers(user),
    )

    assert response.status_code == 404


def test_create_order_zero_quantity(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    response = client.post(
        "/orders/",
        json=create_order_data(
            customer.customer_id,
            product.product_id,
            quantity=0,
        ),
        headers=order_headers(user),
    )

    assert response.status_code == 422


# GET ORDER TESTS

def test_get_orders(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    create_existing_order(db_session, user, customer, product)
    create_existing_order(db_session, user, customer, product)

    response = client.get(
        "/orders/",
        headers=order_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_orders_search(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    create_existing_order(
        db_session, user, customer, product, status="Pending"
    )
    create_existing_order(
        db_session, user, customer, product, status="Processing"
    )

    response = client.get(
        "/orders/?search=Pending",
        headers=order_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["order_status"] == "Pending"


def test_get_orders_pagination(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    for _ in range(5):
        create_existing_order(db_session, user, customer, product)

    response = client.get(
        "/orders/?page=1&limit=2",
        headers=order_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_orders_invalid_pagination(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/orders/?page=0",
        headers=order_headers(user),
    )

    assert response.status_code == 422


def test_get_order_by_id(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(db_session, user, customer, product)

    response = client.get(
        f"/orders/{order.order_id}",
        headers=order_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["order_id"] == order.order_id


def test_get_nonexistent_order(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/orders/99999",
        headers=order_headers(user),
    )

    assert response.status_code == 404


# UPDATE ORDER TESTS
def test_update_order_rejects_null_quantity(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    order = create_existing_order(
        db_session, user, customer, product, quantity=2
    )

    response = client.put(
        f"/orders/{order.order_id}",
        json={"quantity": None},
        headers=order_headers(user),
    )

    assert response.status_code == 422

    db_session.refresh(order)
    assert order.quantity == 2

def test_update_order_quantity_recalculates_total(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    order = create_existing_order(
        db_session, user, customer, product, quantity=2
    )

    response = client.put(
        f"/orders/{order.order_id}",
        json={"quantity": 5},
        headers=order_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 5

    expected_total = Decimal(str(product.unit_price)) * 5
    assert response.json()["total_amount"] == float(expected_total)

def test_update_order_priority(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(db_session, user, customer, product)

    response = client.put(
        f"/orders/{order.order_id}",
        json={"priority": "High"},
        headers=order_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["priority"] == "High"


def test_update_order_invalid_priority(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(db_session, user, customer, product)

    response = client.put(
        f"/orders/{order.order_id}",
        json={"priority": "Critical"},
        headers=order_headers(user),
    )

    assert response.status_code == 422


def test_update_order_invalid_status(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(db_session, user, customer, product)

    response = client.put(
        f"/orders/{order.order_id}",
        json={"order_status": "Returned"},
        headers=order_headers(user),
    )

    assert response.status_code == 422


def test_update_order_terminal_status_rejected(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(db_session, user, customer, product)

    response = client.put(
        f"/orders/{order.order_id}",
        json={"order_status": "Shipped"},
        headers=order_headers(user),
    )

    assert response.status_code == 409


def test_update_shipped_order_rejected(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(
        db_session, user, customer, product, status="Shipped"
    )

    response = client.put(
        f"/orders/{order.order_id}",
        json={"quantity": 5},
        headers=order_headers(user),
    )

    assert response.status_code == 409


def test_update_nonexistent_order(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.put(
        "/orders/99999",
        json={"quantity": 5},
        headers=order_headers(user),
    )

    assert response.status_code == 404


def test_update_order_customer_not_found(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(db_session, user, customer, product)

    response = client.put(
        f"/orders/{order.order_id}",
        json={"customer_id": 99999},
        headers=order_headers(user),
    )

    assert response.status_code == 404


def test_update_order_product_not_found(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(db_session, user, customer, product)

    response = client.put(
        f"/orders/{order.order_id}",
        json={"product_id": 99999},
        headers=order_headers(user),
    )

    assert response.status_code == 404


# CANCEL ORDER TESTS

def test_cancel_order(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(db_session, user, customer, product)

    response = client.patch(
        f"/orders/{order.order_id}/cancel",
        headers=order_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["order_status"] == "Cancelled"

    db_session.refresh(order)
    assert order.order_status == "Cancelled"


def test_cancel_shipped_order_rejected(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(
        db_session, user, customer, product, status="Shipped"
    )

    response = client.patch(
        f"/orders/{order.order_id}/cancel",
        headers=order_headers(user),
    )

    assert response.status_code == 409


def test_cancel_delivered_order_rejected(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(
        db_session, user, customer, product, status="Delivered"
    )

    response = client.patch(
        f"/orders/{order.order_id}/cancel",
        headers=order_headers(user),
    )

    assert response.status_code == 409


def test_cancel_already_cancelled_order_rejected(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(
        db_session, user, customer, product, status="Cancelled"
    )

    response = client.patch(
        f"/orders/{order.order_id}/cancel",
        headers=order_headers(user),
    )

    assert response.status_code == 409


def test_cancel_nonexistent_order(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.patch(
        "/orders/99999/cancel",
        headers=order_headers(user),
    )

    assert response.status_code == 404


# TENANT ISOLATION TEST

def test_order_from_another_company_is_not_accessible(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    another_company = Company(
        company_name="Another Logistics",
        registration_code="ANOTHER-LOG-01",
        business_email="another@test.com",
        approval_status="Approved",
    )
    db_session.add(another_company)
    db_session.flush()

    other_customer = create_test_customer(
        db_session,
        another_company.company_id,
        email="other_order_customer@test.com",
    )
    other_product = create_test_product(
        db_session,
        another_company.company_id,
        sku="OTHER-ORDER-001",
    )

    other_order = Order(
        company_id=another_company.company_id,
        customer_id=other_customer.customer_id,
        product_id=other_product.product_id,
        quantity=2,
        order_status="Pending",
        priority="Normal",
        total_amount=200,
        created_by=None,
    )
    db_session.add(other_order)
    db_session.commit()
    db_session.refresh(other_order)

    response = client.get(
        f"/orders/{other_order.order_id}",
        headers=order_headers(user),
    )

    assert response.status_code == 404
def test_update_order_existing_product_not_found(
    client, db_session, auth_test_data, monkeypatch
):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)
    order = create_existing_order(db_session, user, customer, product)

    original_query = db_session.query

    class MissingProductQuery:
        def filter(self, *args):
            return self

        def first(self):
            return None

    def mock_query(model):
        if model is Product:
            return MissingProductQuery()
        return original_query(model)

    monkeypatch.setattr(db_session, "query", mock_query)

    response = client.put(
        f"/orders/{order.order_id}",
        json={"priority": "High"},
        headers=order_headers(user),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found in your company."
def test_update_order_rejects_null_customer_id(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    order = create_existing_order(
        db_session, user, customer, product
    )

    response = client.put(
        f"/orders/{order.order_id}",
        json={"customer_id": None},
        headers=order_headers(user),
    )

    assert response.status_code == 422


def test_update_order_rejects_null_product_id(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    customer = create_test_customer(db_session, user.company_id)
    product = create_test_product(db_session, user.company_id)

    order = create_existing_order(
        db_session, user, customer, product
    )

    response = client.put(
        f"/orders/{order.order_id}",
        json={"product_id": None},
        headers=order_headers(user),
    )

    assert response.status_code == 422