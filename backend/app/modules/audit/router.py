from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.audit.models import AuditLog
from app.modules.audit.schemas import AuditLogRead
from app.modules.audit.service import get_audit_log, list_audit_logs
from app.modules.auth.dependencies import require_role
from app.modules.users.enums import UserRole
from app.modules.users.models import User

router = APIRouter(prefix="/audit-logs", tags=["audit"])


@router.get("", response_model=list[AuditLogRead])
def list_audit_logs_endpoint(
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER, UserRole.VIEWER)),
    db: Session = Depends(get_db),
) -> list[AuditLog]:
    return list_audit_logs(db, current_user.tenant_id)


@router.get("/{audit_log_id}", response_model=AuditLogRead)
def get_audit_log_endpoint(
    audit_log_id: str,
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.MANAGER, UserRole.VIEWER)),
    db: Session = Depends(get_db),
) -> AuditLog:
    return get_audit_log(db, current_user.tenant_id, audit_log_id)
