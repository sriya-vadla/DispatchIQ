
from datetime import datetime, timedelta, timezone

from jose import jwt

from apps.models.product import Product
from apps.models.company import Company
from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM
import pytest
from types import SimpleNamespace
from fastapi import HTTPException
from apps.routes.product import update_product

def product_headers(user):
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


def product_data(sku="SKU-001"):
    return {
        "product_name": "Test Product",
        "category": "Electronics",
        "sku": sku,
        "description": "Product created for testing",
        "unit_price": 1500.00,
        "weight": 2.5,
        "dimensions": "10x10x5",
        "stock_quantity": 50,
    }


def test_create_product(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/products/",
        json=product_data(),
        headers=product_headers(user),
    )

    assert response.status_code == 201
    assert response.json()["product_name"] == "Test Product"
    assert response.json()["sku"] == "SKU-001"


def test_create_product_duplicate_sku(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    db_session.add(
        Product(
            company_id=user.company_id,
            product_name="Existing Product",
            sku="DUP-001",
            unit_price=100,
        )
    )
    db_session.commit()

    response = client.post(
        "/products/",
        json=product_data("DUP-001"),
        headers=product_headers(user),
    )

    assert response.status_code == 409


def test_create_product_without_sku(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/products/",
        json=product_data(None),
        headers=product_headers(user),
    )

    assert response.status_code == 201
    assert response.json()["sku"] is None


def test_create_product_negative_price(client, auth_test_data):
    user = auth_test_data["company_admin"]
    data = product_data()
    data["unit_price"] = -100

    response = client.post(
        "/products/",
        json=data,
        headers=product_headers(user),
    )

    assert response.status_code == 422


def test_create_product_negative_stock(client, auth_test_data):
    user = auth_test_data["company_admin"]
    data = product_data()
    data["stock_quantity"] = -5

    response = client.post(
        "/products/",
        json=data,
        headers=product_headers(user),
    )

    assert response.status_code == 422


def test_get_products(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    db_session.add_all([
        Product(
            company_id=user.company_id,
            product_name="Product One",
            sku="PROD-001",
            unit_price=100,
            status="Available",
        ),
        Product(
            company_id=user.company_id,
            product_name="Product Two",
            sku="PROD-002",
            unit_price=200,
            status="Available",
        ),
        Product(
            company_id=user.company_id,
            product_name="Inactive Product",
            sku="PROD-003",
            unit_price=300,
            status="Inactive",
        ),
    ])
    db_session.commit()

    response = client.get(
        "/products/",
        headers=product_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_products_search(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    db_session.add_all([
        Product(
            company_id=user.company_id,
            product_name="Laptop",
            category="Electronics",
            sku="LAP-001",
            unit_price=50000,
        ),
        Product(
            company_id=user.company_id,
            product_name="Office Chair",
            category="Furniture",
            sku="CHR-001",
            unit_price=5000,
        ),
    ])
    db_session.commit()

    response = client.get(
        "/products/?search=Laptop",
        headers=product_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["product_name"] == "Laptop"


def test_get_products_pagination(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    db_session.add_all([
        Product(
            company_id=user.company_id,
            product_name=f"Product {i}",
            sku=f"PAGE-{i}",
            unit_price=100 + i,
        )
        for i in range(1, 6)
    ])
    db_session.commit()

    response = client.get(
        "/products/?page=1&limit=2",
        headers=product_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_products_invalid_pagination(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/products/?page=0",
        headers=product_headers(user),
    )

    assert response.status_code == 422


def test_get_product_by_id(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    product = Product(
        company_id=user.company_id,
        product_name="Single Product",
        sku="SINGLE-001",
        unit_price=250,
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)

    response = client.get(
        f"/products/{product.product_id}",
        headers=product_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["product_name"] == "Single Product"


def test_get_nonexistent_product(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/products/99999",
        headers=product_headers(user),
    )

    assert response.status_code == 404


def test_update_product(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    product = Product(
        company_id=user.company_id,
        product_name="Old Product",
        sku="UPDATE-001",
        unit_price=100,
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)

    response = client.put(
        f"/products/{product.product_id}",
        json={"product_name": "Updated Product", "unit_price": 250},
        headers=product_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["product_name"] == "Updated Product"
    assert response.json()["unit_price"] == 250


def test_update_product_duplicate_sku(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    first = Product(
        company_id=user.company_id,
        product_name="First Product",
        sku="FIRST-001",
        unit_price=100,
    )
    second = Product(
        company_id=user.company_id,
        product_name="Second Product",
        sku="SECOND-001",
        unit_price=200,
    )
    db_session.add_all([first, second])
    db_session.commit()
    db_session.refresh(second)

    response = client.put(
        f"/products/{second.product_id}",
        json={"sku": "FIRST-001"},
        headers=product_headers(user),
    )

    assert response.status_code == 409


def test_update_nonexistent_product(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.put(
        "/products/99999",
        json={"product_name": "Updated"},
        headers=product_headers(user),
    )

    assert response.status_code == 404


def test_deactivate_product(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    product = Product(
        company_id=user.company_id,
        product_name="Product To Deactivate",
        sku="DEACT-001",
        unit_price=100,
        status="Available",
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)

    response = client.patch(
        f"/products/{product.product_id}/deactivate",
        headers=product_headers(user),
    )

    assert response.status_code == 200

    db_session.refresh(product)
    assert product.status == "Inactive"


def test_deactivate_nonexistent_product(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.patch(
        "/products/99999/deactivate",
        headers=product_headers(user),
    )

    assert response.status_code == 404


def test_product_from_another_company_is_not_accessible(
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

    product = Product(
        company_id=another_company.company_id,
        product_name="Other Company Product",
        sku="OTHER-001",
        unit_price=100,
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)

    response = client.get(
        f"/products/{product.product_id}",
        headers=product_headers(user),
    )

    assert response.status_code == 404

def test_update_product_cannot_change_company_ownership(
    db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    product = Product(
        company_id=user.company_id,
        product_name="Ownership Test Product",
        sku="OWNER-001",
        unit_price=100,
    )
    db_session.add(product)
    db_session.commit()
    db_session.refresh(product)

    data = SimpleNamespace(
        model_dump=lambda exclude_unset=True: {
            "company_id": user.company_id + 1
        }
    )

    with pytest.raises(HTTPException) as exc_info:
        update_product(
            product_id=product.product_id,
            data=data,
            db=db_session,
            current_user=user,
        )

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Company ownership cannot be changed"