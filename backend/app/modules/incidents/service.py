from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.audit.service import create_audit_log
from app.modules.incidents.enums import IncidentStatus
from app.modules.incidents.models import Incident
from app.modules.incidents.schemas import IncidentCreate, IncidentUpdate
from app.modules.incidents.sla import calculate_due_times, now_utc, update_breach_flags
from app.modules.services.models import BusinessService
from app.modules.users.models import User


def _ensure_user(db: Session, tenant_id: str, user_id: str | None, label: str = "User") -> None:
    if user_id is None:
        return
    user_exists = db.scalar(
        select(User.id).where(User.id == user_id, User.tenant_id == tenant_id, User.is_active.is_(True))
    )
    if user_exists is None:
        raise NotFoundError(f"{label} not found")


def _get_service(db: Session, tenant_id: str, service_id: str) -> BusinessService:
    service = db.scalar(
        select(BusinessService).where(BusinessService.id == service_id, BusinessService.tenant_id == tenant_id)
    )
    if service is None:
        raise NotFoundError("Service not found")
    return service


def list_incidents(db: Session, tenant_id: str) -> list[Incident]:
    statement = select(Incident).where(Incident.tenant_id == tenant_id).order_by(Incident.created_at.desc())
    incidents = list(db.scalars(statement))
    for incident in incidents:
        update_breach_flags(incident)
    db.commit()
    return incidents


def get_incident(db: Session, tenant_id: str, incident_id: str) -> Incident:
    incident = db.scalar(select(Incident).where(Incident.id == incident_id, Incident.tenant_id == tenant_id))
    if incident is None:
        raise NotFoundError("Incident not found")
    update_breach_flags(incident)
    db.commit()
    db.refresh(incident)
    return incident


def create_incident(db: Session, tenant_id: str, actor_user_id: str, payload: IncidentCreate) -> Incident:
    service = _get_service(db, tenant_id, payload.service_id)
    _ensure_user(db, tenant_id, payload.assigned_to, "Assignee")
    response_due_at, resolution_due_at = calculate_due_times(service)
    incident = Incident(
        tenant_id=tenant_id,
        service_id=payload.service_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status=IncidentStatus.OPEN,
        assigned_to=payload.assigned_to,
        reported_by=actor_user_id,
        response_due_at=response_due_at,
        resolution_due_at=resolution_due_at,
    )
    db.add(incident)
    db.flush()
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="INCIDENT_CREATED",
        entity_type="Incident",
        entity_id=incident.id,
        metadata={"title": incident.title, "priority": incident.priority.value},
    )
    db.commit()
    db.refresh(incident)
    return incident


def update_incident(
    db: Session,
    tenant_id: str,
    actor_user_id: str,
    incident_id: str,
    payload: IncidentUpdate,
) -> Incident:
    incident = get_incident(db, tenant_id, incident_id)
    changes = payload.model_dump(exclude_unset=True)
    if "assigned_to" in changes:
        _ensure_user(db, tenant_id, changes["assigned_to"], "Assignee")
    old_status = incident.status
    for key, value in changes.items():
        setattr(incident, key, value)
    if "status" in changes and old_status != incident.status:
        action = "INCIDENT_STATUS_CHANGED"
        if incident.status == IncidentStatus.IN_PROGRESS and incident.responded_at is None:
            incident.responded_at = now_utc()
    elif "assigned_to" in changes:
        action = "INCIDENT_ASSIGNED"
    else:
        action = "INCIDENT_UPDATED"
    update_breach_flags(incident)
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action=action,
        entity_type="Incident",
        entity_id=incident.id,
        metadata={"fields": sorted(changes.keys())},
    )
    db.commit()
    db.refresh(incident)
    return incident


def assign_incident(db: Session, tenant_id: str, actor_user_id: str, incident_id: str, assigned_to: str) -> Incident:
    incident = get_incident(db, tenant_id, incident_id)
    _ensure_user(db, tenant_id, assigned_to, "Assignee")
    incident.assigned_to = assigned_to
    update_breach_flags(incident)
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="INCIDENT_ASSIGNED",
        entity_type="Incident",
        entity_id=incident.id,
        metadata={"assigned_to": assigned_to},
    )
    db.commit()
    db.refresh(incident)
    return incident


def resolve_incident(db: Session, tenant_id: str, actor_user_id: str, incident_id: str) -> Incident:
    incident = get_incident(db, tenant_id, incident_id)
    current = now_utc()
    if incident.responded_at is None:
        incident.responded_at = current
    incident.resolved_at = current
    incident.status = IncidentStatus.RESOLVED
    update_breach_flags(incident, current)
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="INCIDENT_RESOLVED",
        entity_type="Incident",
        entity_id=incident.id,
    )
    db.commit()
    db.refresh(incident)
    return incident


def close_incident(db: Session, tenant_id: str, actor_user_id: str, incident_id: str) -> Incident:
    incident = get_incident(db, tenant_id, incident_id)
    incident.status = IncidentStatus.CLOSED
    update_breach_flags(incident)
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="INCIDENT_CLOSED",
        entity_type="Incident",
        entity_id=incident.id,
    )
    db.commit()
    db.refresh(incident)
    return incident
