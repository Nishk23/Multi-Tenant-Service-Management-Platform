from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.auth.schemas import LoginRequest, RegisterTenantRequest, TokenResponse
from app.modules.tenants.models import Tenant
from app.modules.users.enums import UserRole
from app.modules.users.models import User


def register_tenant(db: Session, payload: RegisterTenantRequest) -> TokenResponse:
    existing_tenant = db.scalar(select(Tenant).where(Tenant.slug == payload.tenant_slug))
    if existing_tenant is not None:
        raise ConflictError("Tenant slug already exists")

    tenant = Tenant(name=payload.tenant_name, slug=payload.tenant_slug)
    db.add(tenant)
    db.flush()

    admin = User(
        tenant_id=tenant.id,
        email=payload.admin_email.lower(),
        full_name=payload.admin_full_name,
        hashed_password=hash_password(payload.admin_password),
        role=UserRole.ADMIN,
        is_active=True,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    token = create_access_token(admin.id, {"tenant_id": tenant.id, "role": admin.role.value})
    return TokenResponse(access_token=token)


def login(db: Session, payload: LoginRequest) -> TokenResponse:
    tenant = db.scalar(select(Tenant).where(Tenant.slug == payload.tenant_slug))
    if tenant is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    user = db.scalar(select(User).where(User.tenant_id == tenant.id, User.email == payload.email.lower()))
    if user is None or not user.is_active or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(user.id, {"tenant_id": user.tenant_id, "role": user.role.value})
    return TokenResponse(access_token=token)
