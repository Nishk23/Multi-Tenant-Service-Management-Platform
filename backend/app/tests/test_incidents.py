from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.tests.conftest import force_incident_due_in_past


def test_incident_creation_calculates_sla_due_times(
    client: TestClient,
    tenant_a: dict,
    business_service: dict,
) -> None:
    response = client.post(
        "/api/v1/incidents",
        headers=tenant_a["headers"],
        json={"service_id": business_service["id"], "title": "API latency", "priority": "P2"},
    )

    body = response.json()
    response_due_at = datetime.fromisoformat(body["response_due_at"])
    resolution_due_at = datetime.fromisoformat(body["resolution_due_at"])
    assert response.status_code == 201
    assert response_due_at < resolution_due_at
    assert body["status"] == "OPEN"


def test_assign_incident_sets_assignee_and_audit_log(
    client: TestClient,
    tenant_a: dict,
    manager_user: dict,
    incident: dict,
) -> None:
    response = client.post(
        f"/api/v1/incidents/{incident['id']}/assign",
        headers=tenant_a["headers"],
        json={"assigned_to": manager_user["id"]},
    )
    logs = client.get("/api/v1/audit-logs", headers=tenant_a["headers"]).json()

    assert response.status_code == 200
    assert response.json()["assigned_to"] == manager_user["id"]
    assert any(log["action"] == "INCIDENT_ASSIGNED" for log in logs)


def test_resolve_incident_sets_resolved_status(client: TestClient, tenant_a: dict, incident: dict) -> None:
    response = client.post(f"/api/v1/incidents/{incident['id']}/resolve", headers=tenant_a["headers"])

    assert response.status_code == 200
    assert response.json()["status"] == "RESOLVED"
    assert response.json()["resolved_at"] is not None


def test_sla_breach_detection_on_read(
    client: TestClient,
    db_session: Session,
    tenant_a: dict,
    incident: dict,
) -> None:
    force_incident_due_in_past(db_session, incident["id"])

    response = client.get(f"/api/v1/incidents/{incident['id']}", headers=tenant_a["headers"])

    assert response.status_code == 200
    assert response.json()["is_response_breached"] is True
    assert response.json()["is_resolution_breached"] is True


def test_dashboard_summary_counts_services_incidents_and_breaches(
    client: TestClient,
    db_session: Session,
    tenant_a: dict,
    business_service: dict,
    incident: dict,
) -> None:
    force_incident_due_in_past(db_session, incident["id"])
    client.get(f"/api/v1/incidents/{incident['id']}", headers=tenant_a["headers"])

    response = client.get("/api/v1/dashboard/summary", headers=tenant_a["headers"])

    assert response.status_code == 200
    assert response.json() == {
        "total_services": 1,
        "open_incidents": 1,
        "resolved_incidents": 0,
        "sla_breaches": 1,
    }


def test_dashboard_bucket_endpoints(client: TestClient, tenant_a: dict, incident: dict) -> None:
    priority = client.get("/api/v1/dashboard/incidents-by-priority", headers=tenant_a["headers"])
    status = client.get("/api/v1/dashboard/incidents-by-status", headers=tenant_a["headers"])

    assert priority.status_code == 200
    assert {"key": "P1", "count": 1} in priority.json()
    assert status.status_code == 200
    assert {"key": "OPEN", "count": 1} in status.json()
