from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.audit.models import AuditLog


def create_audit_log(
    db: Session,
    *,
    tenant_id: str,
    actor_user_id: str,
    action: str,
    entity_type: str,
    entity_id: str,
    metadata: dict[str, Any] | None = None,
) -> AuditLog:
    log = AuditLog(
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        metadata_=metadata or {},
    )
    db.add(log)
    return log


def list_audit_logs(db: Session, tenant_id: str) -> list[AuditLog]:
    statement = select(AuditLog).where(AuditLog.tenant_id == tenant_id).order_by(AuditLog.created_at.desc())
    return list(db.scalars(statement))


def get_audit_log(db: Session, tenant_id: str, audit_log_id: str) -> AuditLog:
    log = db.scalar(select(AuditLog).where(AuditLog.id == audit_log_id, AuditLog.tenant_id == tenant_id))
    if log is None:
        raise NotFoundError("Audit log not found")
    return log
