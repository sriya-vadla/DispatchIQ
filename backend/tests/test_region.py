
import secrets
from datetime import datetime, timedelta, timezone

from jose import jwt
import pytest

from apps.models.region import Region
from apps.models.shipment import Shipment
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


def create_region(db, company_id, name=None, zone="South"):
    region = Region(
        company_id=company_id,
        region_name=name or f"Test Region {secrets.token_hex(4)}",
        zone=zone,
    )
    db.add(region)
    db.commit()
    db.refresh(region)
    return region


def create_second_company_user(db):
    company = Company(
        company_name="Second Region Company",
        registration_code="REGION-SECOND",
        business_email="second.region@test.com",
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
        email="second.region.admin@test.com",
        password_hash=hash_password("TestPassword123!"),
        status="Active",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return company, user


# ---------------------------------------------------------
# CREATE REGION TESTS
# ---------------------------------------------------------

def test_create_region(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/regions/",
        json={
            "region_name": "Hyderabad Region",
            "zone": "South",
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 201
    assert response.json()["region_name"] == "Hyderabad Region"
    assert response.json()["zone"] == "South"


def test_create_region_without_zone(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/regions/",
        json={"region_name": "Central Region"},
        headers=auth_headers(user),
    )

    assert response.status_code == 201
    assert response.json()["zone"] is None


def test_create_duplicate_region(client, auth_test_data):
    user = auth_test_data["company_admin"]

    payload = {
        "region_name": "Duplicate Region",
        "zone": "South",
    }

    first = client.post(
        "/regions/",
        json=payload,
        headers=auth_headers(user),
    )
    assert first.status_code == 201

    second = client.post(
        "/regions/",
        json=payload,
        headers=auth_headers(user),
    )

    assert second.status_code == 409
    assert second.json()["detail"] == (
        "Region already exists in your company."
    )


def test_create_region_missing_name(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/regions/",
        json={"zone": "South"},
        headers=auth_headers(user),
    )

    assert response.status_code == 422


def test_create_region_empty_name(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.post(
        "/regions/",
        json={"region_name": "", "zone": "South"},
        headers=auth_headers(user),
    )

    # The schema does not define a minimum string length.
    assert response.status_code == 201


# ---------------------------------------------------------
# GET ALL REGIONS TESTS
# ---------------------------------------------------------

def test_get_regions(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    create_region(db_session, user.company_id)

    response = client.get(
        "/regions/",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_get_regions_search_by_name(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    create_region(
        db_session,
        user.company_id,
        name="Hyderabad Zone",
    )
    create_region(
        db_session,
        user.company_id,
        name="Mumbai Zone",
    )

    response = client.get(
        "/regions/?search=Hyderabad",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["region_name"] == "Hyderabad Zone"


def test_get_regions_search_by_zone(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    create_region(
        db_session,
        user.company_id,
        name="Region North",
        zone="North",
    )
    create_region(
        db_session,
        user.company_id,
        name="Region South",
        zone="South",
    )

    response = client.get(
        "/regions/?search=North",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["zone"] == "North"


def test_get_regions_pagination(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    for i in range(3):
        create_region(
            db_session,
            user.company_id,
            name=f"Pagination Region {i}",
        )

    response = client.get(
        "/regions/?page=1&limit=2",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_regions_invalid_page(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/regions/?page=0",
        headers=auth_headers(user),
    )

    assert response.status_code == 422


def test_get_regions_invalid_limit(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/regions/?limit=101",
        headers=auth_headers(user),
    )

    assert response.status_code == 422


def test_get_regions_empty_search(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/regions/?search=",
        headers=auth_headers(user),
    )

    assert response.status_code == 200


# ---------------------------------------------------------
# GET REGION BY ID TESTS
# ---------------------------------------------------------

def test_get_region_by_id(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    region = create_region(db_session, user.company_id)

    response = client.get(
        f"/regions/{region.region_id}",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["region_id"] == region.region_id


def test_get_nonexistent_region(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.get(
        "/regions/99999",
        headers=auth_headers(user),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Region not found."


# ---------------------------------------------------------
# UPDATE REGION TESTS
# ---------------------------------------------------------

def test_update_region(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    region = create_region(db_session, user.company_id)

    response = client.put(
        f"/regions/{region.region_id}",
        json={
            "region_name": "Updated Region",
            "zone": "West",
        },
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["region_name"] == "Updated Region"
    assert response.json()["zone"] == "West"


def test_update_region_name_only(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    region = create_region(
        db_session,
        user.company_id,
        name="Original Region",
        zone="South",
    )

    response = client.put(
        f"/regions/{region.region_id}",
        json={"region_name": "New Region Name"},
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["region_name"] == "New Region Name"
    assert response.json()["zone"] == "South"


def test_update_region_zone_only(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    region = create_region(
        db_session,
        user.company_id,
        zone="South",
    )

    response = client.put(
        f"/regions/{region.region_id}",
        json={"zone": "East"},
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["zone"] == "East"


def test_update_region_duplicate_name(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]

    create_region(
        db_session,
        user.company_id,
        name="Existing Region",
    )
    region = create_region(
        db_session,
        user.company_id,
        name="Another Region",
    )

    response = client.put(
        f"/regions/{region.region_id}",
        json={"region_name": "Existing Region"},
        headers=auth_headers(user),
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Region name already exists in your company."
    )


def test_update_region_same_name_allowed(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    region = create_region(
        db_session,
        user.company_id,
        name="Same Region",
    )

    response = client.put(
        f"/regions/{region.region_id}",
        json={"region_name": "Same Region"},
        headers=auth_headers(user),
    )

    assert response.status_code == 200


def test_update_nonexistent_region(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.put(
        "/regions/99999",
        json={"region_name": "Updated Region"},
        headers=auth_headers(user),
    )

    assert response.status_code == 404


def test_update_region_empty_payload(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    region = create_region(db_session, user.company_id)

    response = client.put(
        f"/regions/{region.region_id}",
        json={},
        headers=auth_headers(user),
    )

    assert response.status_code == 200


# ---------------------------------------------------------
# DELETE REGION TESTS
# ---------------------------------------------------------

def test_delete_region(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    region = create_region(db_session, user.company_id)

    response = client.delete(
        f"/regions/{region.region_id}",
        headers=auth_headers(user),
    )

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Region deleted successfully."
    )

    deleted = db_session.query(Region).filter(
        Region.region_id == region.region_id
    ).first()

    assert deleted is None


def test_delete_nonexistent_region(client, auth_test_data):
    user = auth_test_data["company_admin"]

    response = client.delete(
        "/regions/99999",
        headers=auth_headers(user),
    )

    assert response.status_code == 404


# ---------------------------------------------------------
# COMPANY ISOLATION TESTS
# ---------------------------------------------------------

def test_company_cannot_view_other_company_region(
    client, db_session, auth_test_data
):
    company, second_user = create_second_company_user(db_session)

    region = create_region(
        db_session,
        company.company_id,
        name="Private Region",
    )

    first_user = auth_test_data["company_admin"]

    response = client.get(
        f"/regions/{region.region_id}",
        headers=auth_headers(first_user),
    )

    assert response.status_code == 404


def test_company_region_list_isolation(
    client, db_session, auth_test_data
):
    company, second_user = create_second_company_user(db_session)

    create_region(
        db_session,
        company.company_id,
        name="Other Company Region",
    )

    first_user = auth_test_data["company_admin"]

    response = client.get(
        "/regions/",
        headers=auth_headers(first_user),
    )

    assert response.status_code == 200
    assert all(
        item["region_name"] != "Other Company Region"
        for item in response.json()
    )


def test_company_cannot_update_other_company_region(
    client, db_session, auth_test_data
):
    company, second_user = create_second_company_user(db_session)

    region = create_region(
        db_session,
        company.company_id,
    )

    first_user = auth_test_data["company_admin"]

    response = client.put(
        f"/regions/{region.region_id}",
        json={"region_name": "Unauthorized Update"},
        headers=auth_headers(first_user),
    )

    assert response.status_code == 404


def test_company_cannot_delete_other_company_region(
    client, db_session, auth_test_data
):
    company, second_user = create_second_company_user(db_session)

    region = create_region(
        db_session,
        company.company_id,
    )

    first_user = auth_test_data["company_admin"]

    response = client.delete(
        f"/regions/{region.region_id}",
        headers=auth_headers(first_user),
    )

    assert response.status_code == 404


# ---------------------------------------------------------
# AUTHENTICATION TESTS
# ---------------------------------------------------------

def test_get_regions_unauthorized(client):
    response = client.get("/regions/")
    assert response.status_code == 401


def test_create_region_unauthorized(client):
    response = client.post(
        "/regions/",
        json={"region_name": "Unauthorized Region"},
    )
    assert response.status_code == 401
