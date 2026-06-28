from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.modules.auth.schemas import LoginRequest, RegisterTenantRequest
from app.modules.auth.service import login, register_tenant
from app.modules.incidents.models import Incident
from app.modules.incidents.schemas import IncidentCreate
from app.modules.incidents.service import create_incident
from app.modules.services.enums import Criticality
from app.modules.services.models import BusinessService
from app.modules.services.schemas import ServiceCreate
from app.modules.services.service import create_service
from app.modules.tenants.models import Tenant
from app.modules.users.enums import UserRole
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate
from app.modules.users.service import create_user


def seed(db: Session) -> None:
    tenant = db.scalar(select(Tenant).where(Tenant.slug == "acme"))
    if tenant is None:
        register_tenant(
            db,
            RegisterTenantRequest(
                tenant_name="Acme Operations",
                tenant_slug="acme",
                admin_email="admin@acme.example",
                admin_full_name="Acme Admin",
                admin_password="ChangeMe123!",
            ),
        )

    admin = db.scalar(select(User).where(User.email == "admin@acme.example"))
    if admin is None:
        raise RuntimeError("Seed admin was not created")

    manager = db.scalar(select(User).where(User.tenant_id == admin.tenant_id, User.email == "manager@acme.example"))
    if manager is None:
        manager = create_user(
            db,
            admin.tenant_id,
            admin.id,
            UserCreate(
                email="manager@acme.example",
                full_name="Maya Manager",
                password="ChangeMe123!",
                role=UserRole.MANAGER,
            ),
        )

    service = db.scalar(
        select(BusinessService).where(
            BusinessService.tenant_id == admin.tenant_id,
            BusinessService.name == "Customer Portal",
        )
    )
    if service is None:
        service = create_service(
            db,
            admin.tenant_id,
            admin.id,
            ServiceCreate(
                name="Customer Portal",
                description="Public customer-facing account portal",
                owner_id=manager.id,
                criticality=Criticality.CRITICAL,
                sla_response_minutes=15,
                sla_resolution_minutes=240,
            ),
        )

    incident = db.scalar(
        select(Incident).where(Incident.tenant_id == admin.tenant_id, Incident.title == "Intermittent login failures")
    )
    if incident is None:
        create_incident(
            db,
            admin.tenant_id,
            admin.id,
            IncidentCreate(
                service_id=service.id,
                title="Intermittent login failures",
                description="Customers report failed login attempts in EU region",
                priority="P2",
                assigned_to=manager.id,
            ),
        )

    token = login(
        db,
        LoginRequest(tenant_slug="acme", email="admin@acme.example", password="ChangeMe123!"),
    )
    print(
        "Seed complete. Login tenant=acme email=admin@acme.example "
        f"password=ChangeMe123! token={token.access_token[:16]}..."
    )


if __name__ == "__main__":
    session = SessionLocal()
    try:
        seed(session)
    finally:
        session.close()
