from datetime import UTC, datetime, timedelta

from app.modules.incidents.models import Incident
from app.modules.services.models import BusinessService


def now_utc() -> datetime:
    return datetime.now(UTC)


def ensure_aware(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value


def calculate_due_times(service: BusinessService, started_at: datetime | None = None) -> tuple[datetime, datetime]:
    base = started_at or now_utc()
    return (
        base + timedelta(minutes=service.sla_response_minutes),
        base + timedelta(minutes=service.sla_resolution_minutes),
    )


def update_breach_flags(incident: Incident, current_time: datetime | None = None) -> None:
    current = current_time or now_utc()
    response_due_at = ensure_aware(incident.response_due_at)
    resolution_due_at = ensure_aware(incident.resolution_due_at)
    resolved_at = ensure_aware(incident.resolved_at) if incident.resolved_at is not None else None
    if incident.responded_at is None and current > response_due_at:
        incident.is_response_breached = True
    if incident.resolved_at is None and current > resolution_due_at:
        incident.is_resolution_breached = True
    if resolved_at is not None and resolved_at > resolution_due_at:
        incident.is_resolution_breached = True
