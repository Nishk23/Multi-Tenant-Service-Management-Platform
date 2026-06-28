from fastapi.testclient import TestClient


def _login(client: TestClient, slug: str, email: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={"tenant_slug": slug, "email": email, "password": "Password123!"},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_viewer_cannot_create_service(client: TestClient, tenant_a: dict, viewer_user: dict) -> None:
    viewer_headers = _login(client, tenant_a["slug"], viewer_user["email"])

    response = client.post(
        "/api/v1/services",
        headers=viewer_headers,
        json={
            "name": "Billing",
            "owner_id": tenant_a["me"]["id"],
            "criticality": "HIGH",
            "sla_response_minutes": 30,
            "sla_resolution_minutes": 240,
        },
    )

    assert response.status_code == 403


def test_analyst_cannot_manage_users(client: TestClient, tenant_a: dict, analyst_user: dict) -> None:
    analyst_headers = _login(client, tenant_a["slug"], analyst_user["email"])

    response = client.get("/api/v1/users", headers=analyst_headers)

    assert response.status_code == 403


def test_manager_can_create_service(client: TestClient, tenant_a: dict, manager_user: dict) -> None:
    manager_headers = _login(client, tenant_a["slug"], manager_user["email"])

    response = client.post(
        "/api/v1/services",
        headers=manager_headers,
        json={
            "name": "Payments",
            "owner_id": manager_user["id"],
            "criticality": "HIGH",
            "sla_response_minutes": 20,
            "sla_resolution_minutes": 180,
        },
    )

    assert response.status_code == 201


def test_viewer_can_read_audit_logs(
    client: TestClient,
    tenant_a: dict,
    viewer_user: dict,
    business_service: dict,
) -> None:
    viewer_headers = _login(client, tenant_a["slug"], viewer_user["email"])

    response = client.get("/api/v1/audit-logs", headers=viewer_headers)

    assert response.status_code == 200
    assert any(log["action"] == "SERVICE_CREATED" for log in response.json())


def test_analyst_can_create_but_not_close_incident(
    client: TestClient,
    tenant_a: dict,
    analyst_user: dict,
    business_service: dict,
) -> None:
    analyst_headers = _login(client, tenant_a["slug"], analyst_user["email"])
    created = client.post(
        "/api/v1/incidents",
        headers=analyst_headers,
        json={"service_id": business_service["id"], "title": "Queue delay", "priority": "P2"},
    )

    closed = client.post(f"/api/v1/incidents/{created.json()['id']}/close", headers=analyst_headers)

    assert created.status_code == 201
    assert closed.status_code == 403
