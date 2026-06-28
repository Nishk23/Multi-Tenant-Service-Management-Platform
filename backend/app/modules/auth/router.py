from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.schemas import CurrentUserResponse, LoginRequest, RegisterTenantRequest, TokenResponse
from app.modules.auth.service import login, register_tenant
from app.modules.users.models import User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register-tenant", response_model=TokenResponse, status_code=201)
def register_tenant_endpoint(payload: RegisterTenantRequest, db: Session = Depends(get_db)) -> TokenResponse:
    return register_tenant(db, payload)


@router.post("/login", response_model=TokenResponse)
def login_endpoint(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    return login(db, payload)


@router.get("/me", response_model=CurrentUserResponse)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
