
from fastapi.testclient import TestClient
from apps import main
from apps.main import app
from types import SimpleNamespace

from apps.dependencies.auth import get_current_platform_super_admin

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "Running"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "Healthy",
        "service": "DispatchIQ Backend"
    }


def test_openapi_documentation():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "paths" in response.json()


def test_database_health_hides_connection_details(monkeypatch):
    class FailingEngine:
        def connect(self):
            raise RuntimeError("sensitive database connection detail")

    monkeypatch.setattr(main, "engine", FailingEngine())

    response = client.get("/health/db")

    assert response.status_code == 200
    assert response.json() == {
        "status": "Error",
        "message": "Database connection unavailable",
    }
def test_platform_company_endpoint_requires_authentication():
    response = client.get("/platform/companies/pending")

    assert response.status_code == 401



def test_platform_company_endpoint_rejects_company_admin():
    company_admin = SimpleNamespace(
        company_id=1,
        role=SimpleNamespace(role_name="Admin"),
        _dispatchiq_token_scope="company",
    )

    def reject_company_admin():
        from fastapi import HTTPException, status

        from apps.dependencies.auth import (
            get_current_platform_super_admin,
        )

        return get_current_platform_super_admin(company_admin)

    app.dependency_overrides[get_current_platform_super_admin] = (
        reject_company_admin
    )

    try:
        response = client.get("/platform/companies/pending")
        assert response.status_code == 403
    finally:
        app.dependency_overrides.pop(
            get_current_platform_super_admin,
            None,
        )


def test_platform_company_endpoint_allows_super_admin():
    super_admin = SimpleNamespace(
        company_id=None,
        role=SimpleNamespace(role_name="Super Admin"),
        _dispatchiq_token_scope="platform",
    )

    app.dependency_overrides[get_current_platform_super_admin] = (
        lambda: super_admin
    )

    try:
        response = client.get("/platform/companies/pending")
        assert response.status_code == 200
    finally:
        app.dependency_overrides.pop(
            get_current_platform_super_admin,
            None,
        )

def test_database_health_success(monkeypatch):
    class FakeConnection:
        def __init__(self):
            self.executed_query = None

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            pass

        def execute(self, query):
            self.executed_query = str(query)

    class FakeEngine:
        def __init__(self):
            self.connection = FakeConnection()

        def connect(self):
            return self.connection

    fake_engine = FakeEngine()
    monkeypatch.setattr(main, "engine", fake_engine)

    response = client.get("/health/db")

    assert response.status_code == 200
    assert response.json() == {
        "status": "Connected",
        "database": "PostgreSQL",
        "message": "Database connection successful",
    }
    assert fake_engine.connection.executed_query == "SELECT 1"
