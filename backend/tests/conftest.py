
import pytest

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from apps.models.user import User
from apps.models.company import Company
from apps.models.role import Role
from apps.services.security import hash_password
from apps.database import Base, get_db
import apps.models

from apps.main import app


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
    )

    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.pop(get_db, None)

@pytest.fixture
def auth_test_data(db_session):
    admin_role = Role(role_name="Admin")
    super_admin_role = Role(role_name="Super Admin")

    db_session.add_all([admin_role, super_admin_role])
    db_session.flush()

    company = Company(
        company_name="Test Logistics",
        registration_code="TEST-LOG-01",
        business_email="business@test.com",
        approval_status="Approved",
    )

    db_session.add(company)
    db_session.flush()

    company_admin = User(
        company_id=company.company_id,
        first_name="Test",
        last_name="Admin",
        email="admin@test.com",
        password_hash=hash_password("TestPassword123!"),
        role_id=admin_role.role_id,
        status="Active",
    )

    platform_admin = User(
        company_id=None,
        first_name="Platform",
        last_name="Admin",
        email="superadmin@test.com",
        password_hash=hash_password("TestPassword123!"),
        role_id=super_admin_role.role_id,
        status="Active",
    )

    db_session.add_all([company_admin, platform_admin])
    db_session.commit()

    return {
        "company_admin": company_admin,
        "platform_admin": platform_admin,
        "company": company,
    }
