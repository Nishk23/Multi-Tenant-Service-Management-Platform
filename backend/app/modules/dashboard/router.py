from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.dependencies import require_role
from app.modules.dashboard.schemas import CountBucket, DashboardSummary
from app.modules.dashboard.service import counts_by_priority, counts_by_status, get_summary, sla_breaches
from app.modules.users.enums import UserRole
from app.modules.users.models import User

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

DASHBOARD_ROLES = (UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST, UserRole.VIEWER)


@router.get("/summary", response_model=DashboardSummary)
def summary_endpoint(
    current_user: User = Depends(require_role(*DASHBOARD_ROLES)),
    db: Session = Depends(get_db),
) -> DashboardSummary:
    return get_summary(db, current_user.tenant_id)


@router.get("/incidents-by-priority", response_model=list[CountBucket])
def priority_endpoint(
    current_user: User = Depends(require_role(*DASHBOARD_ROLES)),
    db: Session = Depends(get_db),
) -> list[CountBucket]:
    return counts_by_priority(db, current_user.tenant_id)


@router.get("/incidents-by-status", response_model=list[CountBucket])
def status_endpoint(
    current_user: User = Depends(require_role(*DASHBOARD_ROLES)),
    db: Session = Depends(get_db),
) -> list[CountBucket]:
    return counts_by_status(db, current_user.tenant_id)


@router.get("/sla-breaches", response_model=list[CountBucket])
def breaches_endpoint(
    current_user: User = Depends(require_role(*DASHBOARD_ROLES)),
    db: Session = Depends(get_db),
) -> list[CountBucket]:
    return sla_breaches(db, current_user.tenant_id)
