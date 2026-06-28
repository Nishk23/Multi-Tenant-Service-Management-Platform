from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.dashboard.schemas import CountBucket, DashboardSummary
from app.modules.incidents.enums import IncidentStatus
from app.modules.incidents.models import Incident
from app.modules.services.models import BusinessService


def get_summary(db: Session, tenant_id: str) -> DashboardSummary:
    total_services = (
        db.scalar(select(func.count()).select_from(BusinessService).where(BusinessService.tenant_id == tenant_id)) or 0
    )
    open_incidents = (
        db.scalar(
            select(func.count()).select_from(Incident).where(
                Incident.tenant_id == tenant_id,
                Incident.status.in_([IncidentStatus.OPEN, IncidentStatus.IN_PROGRESS]),
            )
        )
        or 0
    )
    resolved_incidents = (
        db.scalar(
            select(func.count()).select_from(Incident).where(
                Incident.tenant_id == tenant_id,
                Incident.status.in_([IncidentStatus.RESOLVED, IncidentStatus.CLOSED]),
            )
        )
        or 0
    )
    sla_breaches = (
        db.scalar(
            select(func.count()).select_from(Incident).where(
                Incident.tenant_id == tenant_id,
                (Incident.is_response_breached.is_(True)) | (Incident.is_resolution_breached.is_(True)),
            )
        )
        or 0
    )
    return DashboardSummary(
        total_services=total_services,
        open_incidents=open_incidents,
        resolved_incidents=resolved_incidents,
        sla_breaches=sla_breaches,
    )


def counts_by_priority(db: Session, tenant_id: str) -> list[CountBucket]:
    rows = db.execute(
        select(Incident.priority, func.count()).where(Incident.tenant_id == tenant_id).group_by(Incident.priority)
    )
    return [CountBucket(key=priority.value, count=count) for priority, count in rows]


def counts_by_status(db: Session, tenant_id: str) -> list[CountBucket]:
    rows = db.execute(
        select(Incident.status, func.count()).where(Incident.tenant_id == tenant_id).group_by(Incident.status)
    )
    return [CountBucket(key=status.value, count=count) for status, count in rows]


def sla_breaches(db: Session, tenant_id: str) -> list[CountBucket]:
    response = (
        db.scalar(
            select(func.count()).select_from(Incident).where(
                Incident.tenant_id == tenant_id, Incident.is_response_breached.is_(True)
            )
        )
        or 0
    )
    resolution = (
        db.scalar(
            select(func.count()).select_from(Incident).where(
                Incident.tenant_id == tenant_id, Incident.is_resolution_breached.is_(True)
            )
        )
        or 0
    )
    return [CountBucket(key="response", count=response), CountBucket(key="resolution", count=resolution)]
