from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.modules.incidents.enums import IncidentPriority, IncidentStatus


class IncidentCreate(BaseModel):
    service_id: str
    title: str = Field(min_length=3, max_length=255)
    description: str | None = None
    priority: IncidentPriority
    assigned_to: str | None = None


class IncidentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = None
    priority: IncidentPriority | None = None
    status: IncidentStatus | None = None
    assigned_to: str | None = None


class IncidentAssign(BaseModel):
    assigned_to: str


class IncidentRead(BaseModel):
    id: str
    tenant_id: str
    service_id: str
    title: str
    description: str | None
    priority: IncidentPriority
    status: IncidentStatus
    assigned_to: str | None
    reported_by: str
    response_due_at: datetime
    resolution_due_at: datetime
    responded_at: datetime | None
    resolved_at: datetime | None
    is_response_breached: bool
    is_resolution_breached: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
