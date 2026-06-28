from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.modules.audit.service import create_audit_log
from app.modules.services.models import BusinessService
from app.modules.services.schemas import ServiceCreate, ServiceUpdate
from app.modules.users.models import User


def _ensure_tenant_user(db: Session, tenant_id: str, user_id: str) -> None:
    user_exists = db.scalar(
        select(User.id).where(User.id == user_id, User.tenant_id == tenant_id, User.is_active.is_(True))
    )
    if user_exists is None:
        raise NotFoundError("Owner not found")


def list_services(db: Session, tenant_id: str) -> list[BusinessService]:
    return list(
        db.scalars(select(BusinessService).where(BusinessService.tenant_id == tenant_id).order_by(BusinessService.name))
    )


def get_service(db: Session, tenant_id: str, service_id: str) -> BusinessService:
    service = db.scalar(
        select(BusinessService).where(BusinessService.id == service_id, BusinessService.tenant_id == tenant_id)
    )
    if service is None:
        raise NotFoundError("Service not found")
    return service


def create_service(db: Session, tenant_id: str, actor_user_id: str, payload: ServiceCreate) -> BusinessService:
    _ensure_tenant_user(db, tenant_id, payload.owner_id)
    service = BusinessService(tenant_id=tenant_id, **payload.model_dump())
    db.add(service)
    db.flush()
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="SERVICE_CREATED",
        entity_type="BusinessService",
        entity_id=service.id,
        metadata={"name": service.name, "criticality": service.criticality.value},
    )
    db.commit()
    db.refresh(service)
    return service


def update_service(
    db: Session,
    tenant_id: str,
    actor_user_id: str,
    service_id: str,
    payload: ServiceUpdate,
) -> BusinessService:
    service = get_service(db, tenant_id, service_id)
    changes = payload.model_dump(exclude_unset=True)
    if "owner_id" in changes and changes["owner_id"] is not None:
        _ensure_tenant_user(db, tenant_id, changes["owner_id"])
    for key, value in changes.items():
        setattr(service, key, value)
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="SERVICE_UPDATED",
        entity_type="BusinessService",
        entity_id=service.id,
        metadata={"fields": sorted(changes.keys())},
    )
    db.commit()
    db.refresh(service)
    return service


def delete_service(db: Session, tenant_id: str, actor_user_id: str, service_id: str) -> None:
    service = get_service(db, tenant_id, service_id)
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="SERVICE_DELETED",
        entity_type="BusinessService",
        entity_id=service.id,
        metadata={"name": service.name},
    )
    db.delete(service)
    db.commit()
