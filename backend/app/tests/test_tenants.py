from fastapi.testclient import TestClient


def test_tenant_cannot_get_other_tenant_service(
    client: TestClient,
    tenant_a: dict,
    tenant_b: dict,
    business_service: dict,
) -> None:
    response = client.get(f"/api/v1/services/{business_service['id']}", headers=tenant_b["headers"])

    assert response.status_code == 404


def test_tenant_cannot_get_other_tenant_incident(
    client: TestClient,
    tenant_b: dict,
    incident: dict,
) -> None:
    response = client.get(f"/api/v1/incidents/{incident['id']}", headers=tenant_b["headers"])

    assert response.status_code == 404


def test_users_list_is_tenant_scoped(client: TestClient, tenant_a: dict, tenant_b: dict, manager_user: dict) -> None:
    response = client.get("/api/v1/users", headers=tenant_b["headers"])

    emails = {user["email"] for user in response.json()}
    assert response.status_code == 200
    assert "admin@tenant-b.example" in emails
    assert manager_user["email"] not in emails


def test_audit_logs_are_tenant_scoped(client: TestClient, tenant_b: dict, business_service: dict) -> None:
    response = client.get("/api/v1/audit-logs", headers=tenant_b["headers"])

    assert response.status_code == 200
    assert response.json() == []


def test_cannot_assign_incident_to_other_tenant_user(
    client: TestClient,
    tenant_b: dict,
    incident: dict,
) -> None:
    response = client.post(
        f"/api/v1/incidents/{incident['id']}/assign",
        headers=tenant_b["headers"],
        json={"assigned_to": tenant_b["me"]["id"]},
    )

    assert response.status_code == 404


def test_service_owner_must_belong_to_current_tenant(client: TestClient, tenant_a: dict, tenant_b: dict) -> None:
    response = client.post(
        "/api/v1/services",
        headers=tenant_a["headers"],
        json={
            "name": "Foreign Owner Service",
            "owner_id": tenant_b["me"]["id"],
            "criticality": "LOW",
            "sla_response_minutes": 60,
            "sla_resolution_minutes": 600,
        },
    )

    assert response.status_code == 404
