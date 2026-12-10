
from datetime import datetime, timedelta, timezone
import secrets

from jose import jwt

from apps.models.courier import Courier
from apps.models.company import Company
from apps.models.user import User
from apps.models.role import Role
from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM
from apps.services.security import hash_password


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


def create_courier(db, company_id, name="Test Express",
                   service_type="Standard", status="Active"):
    courier = Courier(
        company_id=company_id,
        courier_name=name,
        contact_person="Test Contact",
        phone="9876543210",
        email=f"{secrets.token_hex(4)}@courier.test",
        service_type=service_type,
        status=status,
    )
    db.add(courier)
    db.commit()
    db.refresh(courier)
    return courier


def create_second_company_admin(db):
    company = Company(
        company_name="Second Courier Company",
        registration_code=f"COURIER-{secrets.token_hex(4)}",
        business_email=f"{secrets.token_hex(4)}@second.test",
        approval_status="Approved",
    )
    db.add(company)
    db.commit()
    db.refresh(company)

    admin_role = db.query(Role).filter(
        Role.role_name == "Admin"
    ).first()

    user = User(
        company_id=company.company_id,
        role_id=admin_role.role_id,
        first_name="Second",
        last_name="Admin",
        email=f"{secrets.token_hex(4)}@second.test",
        password_hash=hash_password("TestPassword123!"),
        status="Active",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return user


# -------------------------------------------------
# CREATE COURIER
# -------------------------------------------------

def test_create_courier(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/couriers/",
        json={
            "courier_name": "Blue Dart",
            "contact_person": "Ravi",
            "phone": "9876543210",
            "email": "bluedart@test.com",
            "service_type": "Express",
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 201

    data = response.json()
    assert data["courier_name"] == "Blue Dart"
    assert data["contact_person"] == "Ravi"
    assert data["service_type"] == "Express"
    assert data["status"] == "Active"


def test_create_courier_missing_name(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/couriers/",
        json={
            "phone": "9876543210",
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 422


def test_create_courier_optional_fields(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/couriers/",
        json={"courier_name": "Local Delivery"},
        headers=auth_headers(user),
    )

    assert response.status_code == 201
    assert response.json()["courier_name"] == "Local Delivery"
    assert response.json()["phone"] is None


# -------------------------------------------------
# GET COURIERS
# -------------------------------------------------

def test_get_couriers(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]

    create_courier(db_session, user.company_id, "Blue Dart")
    create_courier(db_session, user.company_id, "Delhivery")

    response = client.get(
        "/couriers/",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_couriers_search_by_name(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    create_courier(db_session, user.company_id, "Blue Dart")
    create_courier(db_session, user.company_id, "Delhivery")

    response = client.get(
        "/couriers/?search=Blue",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["courier_name"] == "Blue Dart"


def test_get_couriers_search_by_service_type(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    create_courier(
        db_session, user.company_id,
        "Courier One", service_type="Express"
    )
    create_courier(
        db_session, user.company_id,
        "Courier Two", service_type="Standard"
    )

    response = client.get(
        "/couriers/?search=Express",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["service_type"] == "Express"


def test_get_couriers_pagination(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    for i in range(5):
        create_courier(
            db_session, user.company_id,
            name=f"Courier {i}"
        )

    response = client.get(
        "/couriers/?page=1&limit=2",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_couriers_invalid_pagination(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/couriers/?page=0",
        headers=auth_headers(user),
    )

    assert response.status_code == 422


def test_get_couriers_limit_above_maximum(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/couriers/?limit=101",
        headers=auth_headers(user),
    )

    assert response.status_code == 422


# -------------------------------------------------
# GET COURIER BY ID
# -------------------------------------------------

def test_get_courier_by_id(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    courier = create_courier(db_session, user.company_id)

    response = client.get(
        f"/couriers/{courier.courier_id}",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["courier_id"] == courier.courier_id


def test_get_nonexistent_courier(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/couriers/99999",
        headers=auth_headers(user),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Courier not found."


# -------------------------------------------------
# UPDATE COURIER
# -------------------------------------------------

def test_update_courier(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    courier = create_courier(db_session, user.company_id)

    response = client.put(
        f"/couriers/{courier.courier_id}",
        json={
            "courier_name": "Updated Express",
            "phone": "9999999999",
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["courier_name"] == "Updated Express"
    assert response.json()["phone"] == "9999999999"


def test_update_courier_status_inactive(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    courier = create_courier(db_session, user.company_id)

    response = client.put(
        f"/couriers/{courier.courier_id}",
        json={"status": "Inactive"},
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Inactive"


def test_update_courier_invalid_status(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    courier = create_courier(db_session, user.company_id)

    response = client.put(
        f"/couriers/{courier.courier_id}",
        json={"status": "Blocked"},
        headers=auth_headers(user),
    )

    assert response.status_code == 422
    assert response.json()["detail"] == (
        "Status must be Active or Inactive."
    )


def test_update_nonexistent_courier(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]

    response = client.put(
        "/couriers/99999",
        json={"courier_name": "Updated Name"},
        headers=auth_headers(user),
    )

    assert response.status_code == 404


# -------------------------------------------------
# DEACTIVATE COURIER
# -------------------------------------------------

def test_deactivate_courier(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    courier = create_courier(db_session, user.company_id)

    response = client.patch(
        f"/couriers/{courier.courier_id}/deactivate",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Courier deactivated successfully."
    )

    db_session.refresh(courier)
    assert courier.status == "Inactive"


def test_deactivate_nonexistent_courier(
    client, auth_test_data
):
    user = auth_test_data["company_admin"]

    response = client.patch(
        "/couriers/99999/deactivate",
        headers=auth_headers(user),
    )

    assert response.status_code == 404


# -------------------------------------------------
# TENANT ISOLATION
# -------------------------------------------------

def test_courier_from_another_company_not_accessible(
    client, db_session, auth_test_data
):
    first_user = auth_test_data["company_admin"]

    courier = create_courier(
        db_session, first_user.company_id
    )

    second_user = create_second_company_admin(db_session)

    response = client.get(
        f"/couriers/{courier.courier_id}",
        headers=auth_headers(second_user),
    )

    assert response.status_code == 404


def test_get_couriers_only_returns_company_data(
    client, db_session, auth_test_data
):
    first_user = auth_test_data["company_admin"]

    create_courier(
        db_session, first_user.company_id,
        name="First Company Courier"
    )

    second_user = create_second_company_admin(db_session)

    create_courier(
        db_session, second_user.company_id,
        name="Second Company Courier"
    )

    response = client.get(
        "/couriers/",
        headers=auth_headers(first_user),
    )

    assert response.status_code == 200

    names = [
        courier["courier_name"]
        for courier in response.json()
    ]

    assert "First Company Courier" in names
    assert "Second Company Courier" not in names


# -------------------------------------------------
# AUTHENTICATION
# -------------------------------------------------

def test_get_couriers_without_token(client):
    response = client.get("/couriers/")

    assert response.status_code == 401
