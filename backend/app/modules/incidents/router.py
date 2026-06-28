from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.dependencies import require_role
from app.modules.incidents.models import Incident
from app.modules.incidents.schemas import IncidentAssign, IncidentCreate, IncidentRead, IncidentUpdate
from app.modules.incidents.service import (
    assign_incident,
    close_incident,
    create_incident,
    get_incident,
    list_incidents,
    resolve_incident,
    update_incident,
)
from app.modules.users.enums import UserRole
from app.modules.users.models import User

router = APIRouter(prefix="/incidents", tags=["incidents"])

INCIDENT_READ_ROLES = (UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST, UserRole.VIEWER)
INCIDENT_WRITE_ROLES = (UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST)


@router.get("", response_model=list[IncidentRead])
def list_incidents_endpoint(
    current_user: User = Depends(require_role(*INCIDENT_READ_ROLES)),
    db: Session = Depends(get_db),
) -> list[Incident]:
    return list_incidents(db, current_user.tenant_id)


@router.post("", response_model=IncidentRead, status_code=201)
def create_incident_endpoint(
    payload: IncidentCreate,
    current_user: User = Depends(require_role(*INCIDENT_WRITE_ROLES)),
    db: Session = Depends(get_db),
) -> Incident:
    return create_incident(db, current_user.tenant_id, current_user.id, payload)


@router.get("/{incident_id}", response_model=IncidentRead)
def get_incident_endpoint(
    incident_id: str,
    current_user: User = Depends(require_role(*INCIDENT_READ_ROLES)),
    db: Session = Depends(get_db),
) -> Incident:
    return get_incident(db, current_user.tenant_id, incident_id)


@router.patch("/{incident_id}", response_model=IncidentRead)
def update_incident_endpoint(
    incident_id: str,
    payload: IncidentUpdate,
    current_user: User = Depends(require_role(*INCIDENT_WRITE_ROLES)),
    db: Session = Depends(get_db),
) -> Incident:
    return update_incident(db, current_user.tenant_id, current_user.id, incident_id, payload)


@router.post("/{incident_id}/assign", response_model=IncidentRead)
def assign_incident_endpoint(
    incident_id: str,
    payload: IncidentAssign,
    current_user: User = Depends(require_role(*INCIDENT_WRITE_ROLES)),
    db: Session = Depends(get_db),
) -> Incident:
    return assign_incident(db, current_user.tenant_id, current_user.id, incident_id, payload.assigned_to)


@router.post("/{incident_id}/resolve", response_model=IncidentRead)
def resolve_incident_endpoint(
    incident_id: str,
    current_user: User = Depends(require_role(*INCIDENT_WRITE_ROLES)),
    db: Session = Depends(get_db),
) -> Incident:
    return resolve_incident(db, current_user.tenant_id, current_user.id, incident_id)


@router.post("/{incident_id}/close", response_model=IncidentRead)
def close_incident_endpoint(
    incident_id: str,
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER)),
    db: Session = Depends(get_db),
) -> Incident:
    return close_incident(db, current_user.tenant_id, current_user.id, incident_id)
