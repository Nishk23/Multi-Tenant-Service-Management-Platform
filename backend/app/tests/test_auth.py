from fastapi.testclient import TestClient

from app.tests.conftest import auth_headers, register_tenant


def test_register_tenant_returns_token_and_current_user(client: TestClient) -> None:
    tenant = register_tenant(client, "acme")

    response = client.get("/api/v1/auth/me", headers=tenant["headers"])

    assert response.status_code == 200
    assert response.json()["email"] == "admin@acme.example"
    assert response.json()["role"] == "ADMIN"


def test_duplicate_tenant_slug_is_rejected(client: TestClient) -> None:
    register_tenant(client, "acme")

    response = client.post(
        "/api/v1/auth/register-tenant",
        json={
            "tenant_name": "Acme Two",
            "tenant_slug": "acme",
            "admin_email": "second@acme.example",
            "admin_full_name": "Second Admin",
            "admin_password": "Password123!",
        },
    )

    assert response.status_code == 409


def test_login_success(client: TestClient) -> None:
    register_tenant(client, "acme")

    response = client.post(
        "/api/v1/auth/login",
        json={"tenant_slug": "acme", "email": "admin@acme.example", "password": "Password123!"},
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


def test_invalid_login_is_rejected(client: TestClient) -> None:
    register_tenant(client, "acme")

    response = client.post(
        "/api/v1/auth/login",
        json={"tenant_slug": "acme", "email": "admin@acme.example", "password": "wrong-password"},
    )

    assert response.status_code == 401


def test_protected_route_requires_jwt(client: TestClient) -> None:
    response = client.get("/api/v1/services")

    assert response.status_code == 401


def test_invalid_jwt_is_rejected(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me", headers=auth_headers("not-a-real-token"))

    assert response.status_code == 401
