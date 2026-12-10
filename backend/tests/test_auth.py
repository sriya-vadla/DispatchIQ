
from datetime import datetime, timedelta, timezone

from jose import jwt

from apps.services.auth_service import JWT_SECRET_KEY, JWT_ALGORITHM

def test_login_with_invalid_password(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "admin@test.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_login_with_invalid_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "wrong@test.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 401


def test_successful_company_login(client, auth_test_data):
    response = client.post(
        "/auth/login",
        json={
            "email": "admin@test.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["user"]["email"] == "admin@test.com"
def test_successful_platform_login(client, auth_test_data):
    response = client.post(
        "/platform/auth/login",
        json={
            "email": "superadmin@test.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["user"]["email"] == "superadmin@test.com"


def test_expired_jwt_is_rejected(client, auth_test_data):
    user = auth_test_data["company_admin"]

    token = jwt.encode(
        {
            "sub": str(user.user_id),
            "company_id": user.company_id,
            "role": "Admin",
            "scope": "company",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=5),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/customers/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_jwt_without_expiration_is_rejected(client, auth_test_data):
    user = auth_test_data["company_admin"]

    token = jwt.encode(
        {
            "sub": str(user.user_id),
            "company_id": user.company_id,
            "role": "Admin",
            "scope": "company",
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/customers/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_malformed_jwt_is_rejected(client):
    response = client.get(
        "/customers/",
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401


def test_invalid_user_id_in_jwt_is_rejected(client):
    token = jwt.encode(
        {
            "sub": "invalid-user-id",
            "company_id": 1,
            "role": "Admin",
            "scope": "company",
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/customers/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
def create_test_token(user, role="Admin", company_id=None, scope="company"):
    return jwt.encode(
        {
            "sub": str(user.user_id),
            "company_id": (
                user.company_id if company_id is None else company_id
            ),
            "role": role,
            "scope": scope,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

def test_inactive_user_token_is_rejected(client, db_session, auth_test_data):
    user = auth_test_data["company_admin"]
    user.status = "Inactive"
    db_session.commit()

    token = create_test_token(user)

    response = client.get(
        "/customers/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_unapproved_company_token_is_rejected(
    client, db_session, auth_test_data
):
    user = auth_test_data["company_admin"]
    company = auth_test_data["company"]

    company.approval_status = "Pending"
    db_session.commit()

    token = create_test_token(user)

    response = client.get(
        "/customers/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_mismatched_company_id_token_is_rejected(client, auth_test_data):
    user = auth_test_data["company_admin"]

    token = create_test_token(
        user,
        company_id=user.company_id + 999,
    )

    response = client.get(
        "/customers/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_incorrect_role_in_token_is_rejected(client, auth_test_data):
    user = auth_test_data["company_admin"]

    token = create_test_token(user, role="Super Admin")

    response = client.get(
        "/customers/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401

def test_company_login_rejects_platform_admin(client, auth_test_data):
    response = client.post(
        "/auth/login",
        json={
            "email": "superadmin@test.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid company account credentials."
    )


def test_platform_login_rejects_company_admin(client, auth_test_data):
    response = client.post(
        "/platform/auth/login",
        json={
            "email": "admin@test.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid platform administrator credentials."
    )
