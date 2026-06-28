from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.modules.audit.service import create_audit_log
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate, UserUpdate


def list_users(db: Session, tenant_id: str) -> list[User]:
    return list(db.scalars(select(User).where(User.tenant_id == tenant_id).order_by(User.created_at.desc())))


def get_user(db: Session, tenant_id: str, user_id: str) -> User:
    user = db.scalar(select(User).where(User.id == user_id, User.tenant_id == tenant_id))
    if user is None:
        raise NotFoundError("User not found")
    return user


def create_user(db: Session, tenant_id: str, actor_user_id: str, payload: UserCreate) -> User:
    existing = db.scalar(select(User).where(User.tenant_id == tenant_id, User.email == payload.email.lower()))
    if existing is not None:
        raise ConflictError("User email already exists in this tenant")
    user = User(
        tenant_id=tenant_id,
        email=payload.email.lower(),
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role=payload.role,
        is_active=True,
    )
    db.add(user)
    db.flush()
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="USER_CREATED",
        entity_type="User",
        entity_id=user.id,
        metadata={"email": user.email, "role": user.role.value},
    )
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, tenant_id: str, actor_user_id: str, user_id: str, payload: UserUpdate) -> User:
    user = get_user(db, tenant_id, user_id)
    changes = payload.model_dump(exclude_unset=True)
    if "password" in changes:
        user.hashed_password = hash_password(changes.pop("password"))
    for key, value in changes.items():
        setattr(user, key, value)
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="USER_UPDATED",
        entity_type="User",
        entity_id=user.id,
        metadata={"fields": sorted(changes.keys())},
    )
    db.commit()
    db.refresh(user)
    return user


def deactivate_user(db: Session, tenant_id: str, actor_user_id: str, user_id: str) -> None:
    user = get_user(db, tenant_id, user_id)
    user.is_active = False
    create_audit_log(
        db,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="USER_DEACTIVATED",
        entity_type="User",
        entity_id=user.id,
    )
    db.commit()
