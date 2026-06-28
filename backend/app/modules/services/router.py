from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.dependencies import require_role
from app.modules.services.models import BusinessService
from app.modules.services.schemas import ServiceCreate, ServiceRead, ServiceUpdate
from app.modules.services.service import create_service, delete_service, get_service, list_services, update_service
from app.modules.users.enums import UserRole
from app.modules.users.models import User

router = APIRouter(prefix="/services", tags=["services"])

SERVICE_READ_ROLES = (UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST, UserRole.VIEWER)
SERVICE_WRITE_ROLES = (UserRole.ADMIN, UserRole.MANAGER)


@router.get("", response_model=list[ServiceRead])
def list_services_endpoint(
    current_user: User = Depends(require_role(*SERVICE_READ_ROLES)),
    db: Session = Depends(get_db),
) -> list[BusinessService]:
    return list_services(db, current_user.tenant_id)


@router.post("", response_model=ServiceRead, status_code=201)
def create_service_endpoint(
    payload: ServiceCreate,
    current_user: User = Depends(require_role(*SERVICE_WRITE_ROLES)),
    db: Session = Depends(get_db),
) -> BusinessService:
    return create_service(db, current_user.tenant_id, current_user.id, payload)


@router.get("/{service_id}", response_model=ServiceRead)
def get_service_endpoint(
    service_id: str,
    current_user: User = Depends(require_role(*SERVICE_READ_ROLES)),
    db: Session = Depends(get_db),
) -> BusinessService:
    return get_service(db, current_user.tenant_id, service_id)


@router.patch("/{service_id}", response_model=ServiceRead)
def update_service_endpoint(
    service_id: str,
    payload: ServiceUpdate,
    current_user: User = Depends(require_role(*SERVICE_WRITE_ROLES)),
    db: Session = Depends(get_db),
) -> BusinessService:
    return update_service(db, current_user.tenant_id, current_user.id, service_id, payload)


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service_endpoint(
    service_id: str,
    current_user: User = Depends(require_role(*SERVICE_WRITE_ROLES)),
    db: Session = Depends(get_db),
) -> None:
    delete_service(db, current_user.tenant_id, current_user.id, service_id)
