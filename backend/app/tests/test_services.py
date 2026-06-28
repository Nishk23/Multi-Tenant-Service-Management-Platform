from fastapi.testclient import TestClient


def test_service_creation_writes_audit_log(client: TestClient, tenant_a: dict, business_service: dict) -> None:
    response = client.get("/api/v1/audit-logs", headers=tenant_a["headers"])

    assert response.status_code == 200
    assert any(
        log["action"] == "SERVICE_CREATED" and log["entity_id"] == business_service["id"] for log in response.json()
    )


def test_service_update_changes_criticality(client: TestClient, tenant_a: dict, business_service: dict) -> None:
    response = client.patch(
        f"/api/v1/services/{business_service['id']}",
        headers=tenant_a["headers"],
        json={"criticality": "HIGH", "sla_response_minutes": 10},
    )

    assert response.status_code == 200
    assert response.json()["criticality"] == "HIGH"
    assert response.json()["sla_response_minutes"] == 10


def test_services_list_returns_tenant_services(client: TestClient, tenant_a: dict, business_service: dict) -> None:
    response = client.get("/api/v1/services", headers=tenant_a["headers"])

    assert response.status_code == 200
    assert [service["id"] for service in response.json()] == [business_service["id"]]


def test_delete_service_removes_it(client: TestClient, tenant_a: dict, business_service: dict) -> None:
    deleted = client.delete(f"/api/v1/services/{business_service['id']}", headers=tenant_a["headers"])
    fetched = client.get(f"/api/v1/services/{business_service['id']}", headers=tenant_a["headers"])

    assert deleted.status_code == 204
    assert fetched.status_code == 404
