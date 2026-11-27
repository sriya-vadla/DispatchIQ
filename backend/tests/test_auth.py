
from fastapi.testclient import TestClient
from apps.main import app

client = TestClient(app)


def test_login_with_invalid_password():
    response = client.post(
        "/auth/login",
        json={
            "email": "admin@dispatchiq.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Invalid email or password, or account is not active."
    )


def test_login_with_invalid_email():
    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "SomePassword123!"
        }
    )

    assert response.status_code == 401


def test_customers_require_authentication():
    response = client.get("/customers/")

    assert response.status_code == 401


def test_products_require_authentication():
    response = client.get("/products/")

    assert response.status_code == 401
