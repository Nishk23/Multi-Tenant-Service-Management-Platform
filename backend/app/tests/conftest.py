import os
from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["JWT_SECRET_KEY"] = "test-secret"
os.environ["ENVIRONMENT"] = "test"
os.environ["OTEL_ENABLED"] = "false"

from app.core.config import get_settings
from app.db.base import Base
from app.db.models import AuditLog, BusinessService, Incident, Tenant, User  # noqa: F401
from app.db.session import get_db
from app.main import create_app


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    get_settings.cache_clear()
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    app = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def register_tenant(client: TestClient, slug: str, email: str | None = None) -> dict[str, Any]:
    response = client.post(
        "/api/v1/auth/register-tenant",
        json={
            "tenant_name": f"{slug.title()} Org",
            "tenant_slug": slug,
            "admin_email": email or f"admin@{slug}.example",
            "admin_full_name": f"{slug.title()} Admin",
            "admin_password": "Password123!",
        },
    )
    assert response.status_code == 201, response.text
    token = response.json()["access_token"]
    me = client.get("/api/v1/auth/me", headers=auth_headers(token)).json()
    return {"token": token, "headers": auth_headers(token), "me": me, "slug": slug}


@pytest.fixture()
def tenant_a(client: TestClient) -> dict[str, Any]:
    return register_tenant(client, "tenant-a")


@pytest.fixture()
def tenant_b(client: TestClient) -> dict[str, Any]:
    return register_tenant(client, "tenant-b")


def create_user_api(client: TestClient, headers: dict[str, str], role: str, email_prefix: str) -> dict[str, Any]:
    response = client.post(
        "/api/v1/users",
        headers=headers,
        json={
            "email": f"{email_prefix}@example.com",
            "full_name": f"{role.title()} User",
            "password": "Password123!",
            "role": role,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture()
def manager_user(client: TestClient, tenant_a: dict[str, Any]) -> dict[str, Any]:
    return create_user_api(client, tenant_a["headers"], "MANAGER", "manager-a")


@pytest.fixture()
def analyst_user(client: TestClient, tenant_a: dict[str, Any]) -> dict[str, Any]:
    return create_user_api(client, tenant_a["headers"], "ANALYST", "analyst-a")


@pytest.fixture()
def viewer_user(client: TestClient, tenant_a: dict[str, Any]) -> dict[str, Any]:
    return create_user_api(client, tenant_a["headers"], "VIEWER", "viewer-a")


@pytest.fixture()
def business_service(client: TestClient, tenant_a: dict[str, Any]) -> dict[str, Any]:
    response = client.post(
        "/api/v1/services",
        headers=tenant_a["headers"],
        json={
            "name": "Customer Portal",
            "description": "Tenant customer login and account portal",
            "owner_id": tenant_a["me"]["id"],
            "criticality": "CRITICAL",
            "sla_response_minutes": 15,
            "sla_resolution_minutes": 240,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture()
def incident(client: TestClient, tenant_a: dict[str, Any], business_service: dict[str, Any]) -> dict[str, Any]:
    response = client.post(
        "/api/v1/incidents",
        headers=tenant_a["headers"],
        json={
            "service_id": business_service["id"],
            "title": "Login outage",
            "description": "Users cannot log in",
            "priority": "P1",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def force_incident_due_in_past(db_session: Session, incident_id: str) -> None:
    incident = db_session.scalar(select(Incident).where(Incident.id == incident_id))
    assert incident is not None
    past = datetime.now(UTC) - timedelta(minutes=5)
    incident.response_due_at = past
    incident.resolution_due_at = past
    db_session.commit()
