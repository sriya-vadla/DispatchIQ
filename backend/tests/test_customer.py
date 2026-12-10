
from datetime import datetime, timedelta, timezone

from jose import jwt

from apps.models.customer import Customer
from apps.models.company import Company
from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM


def customer_headers(user):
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


def customer_data(email="customer@test.com"):
    return {
        "customer_name": "Test Customer",
        "company_name": "Customer Business",
        "email": email,
        "phone": "9876543210",
        "city": "Hyderabad",
        "state": "Telangana",
        "country": "India",
        "customer_type": "Regular",
    }


def test_create_customer(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/customers/",
        json=customer_data(),
        headers=customer_headers(user),
    )

    assert response.status_code == 201
    assert response.json()["email"] == "customer@test.com"


def test_create_duplicate_customer_email(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    db_session.add(Customer(
        company_id=user.company_id,
        customer_name="Existing Customer",
        email="duplicate@test.com",
    ))
    db_session.commit()

    response = client.post(
        "/customers/",
        json=customer_data("duplicate@test.com"),
        headers=customer_headers(user),
    )

    assert response.status_code == 409


def test_create_customer_invalid_email(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/customers/",
        json=customer_data("invalid-email"),
        headers=customer_headers(user),
    )

    assert response.status_code == 422


def test_get_customers(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    db_session.add_all([
        Customer(
            company_id=user.company_id,
            customer_name="Customer One",
            email="one@test.com",
            status="Active",
        ),
        Customer(
            company_id=user.company_id,
            customer_name="Customer Two",
            email="two@test.com",
            status="Active",
        ),
    ])
    db_session.commit()

    response = client.get(
        "/customers/",
        headers=customer_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_customers_search(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    db_session.add_all([
        Customer(
            company_id=user.company_id,
            customer_name="Alpha Customer",
            email="alpha@test.com",
        ),
        Customer(
            company_id=user.company_id,
            customer_name="Beta Customer",
            email="beta@test.com",
        ),
    ])
    db_session.commit()

    response = client.get(
        "/customers/?search=Alpha",
        headers=customer_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_customer_by_id(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    customer = Customer(
        company_id=user.company_id,
        customer_name="Single Customer",
        email="single@test.com",
    )
    db_session.add(customer)
    db_session.commit()
    db_session.refresh(customer)

    response = client.get(
        f"/customers/{customer.customer_id}",
        headers=customer_headers(user),
    )

    assert response.status_code == 200


def test_get_nonexistent_customer(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/customers/99999",
        headers=customer_headers(user),
    )

    assert response.status_code == 404


def test_update_customer(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    customer = Customer(
        company_id=user.company_id,
        customer_name="Old Name",
        email="update@test.com",
    )
    db_session.add(customer)
    db_session.commit()
    db_session.refresh(customer)

    response = client.put(
        f"/customers/{customer.customer_id}",
        json={"customer_name": "Updated Name"},
        headers=customer_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["customer_name"] == "Updated Name"


def test_update_customer_duplicate_email(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    first = Customer(
        company_id=user.company_id,
        customer_name="First",
        email="first@test.com",
    )
    second = Customer(
        company_id=user.company_id,
        customer_name="Second",
        email="second@test.com",
    )
    db_session.add_all([first, second])
    db_session.commit()
    db_session.refresh(second)

    response = client.put(
        f"/customers/{second.customer_id}",
        json={"email": "first@test.com"},
        headers=customer_headers(user),
    )

    assert response.status_code == 409


def test_deactivate_customer(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    customer = Customer(
        company_id=user.company_id,
        customer_name="Deactivate Customer",
        email="deactivate@test.com",
        status="Active",
    )
    db_session.add(customer)
    db_session.commit()
    db_session.refresh(customer)

    response = client.patch(
        f"/customers/{customer.customer_id}/deactivate",
        headers=customer_headers(user),
    )

    assert response.status_code == 200

    db_session.refresh(customer)
    assert customer.status == "Inactive"


def test_deactivate_nonexistent_customer(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.patch(
        "/customers/99999/deactivate",
        headers=customer_headers(user),
    )

    assert response.status_code == 404


def test_customer_from_another_company_is_not_accessible(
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

    customer = Customer(
        company_id=another_company.company_id,
        customer_name="Other Company Customer",
        email="other@test.com",
    )
    db_session.add(customer)
    db_session.commit()
    db_session.refresh(customer)

    response = client.get(
        f"/customers/{customer.customer_id}",
        headers=customer_headers(user),
    )

    assert response.status_code == 404

def test_update_nonexistent_customer(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.put(
        "/customers/99999",
        json={"customer_name": "Updated Customer"},
        headers=customer_headers(user),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found."
