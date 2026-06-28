from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.modules.services.enums import Criticality


class ServiceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    description: str | None = None
    owner_id: str
    criticality: Criticality = Criticality.MEDIUM
    sla_response_minutes: int = Field(gt=0, le=10080)
    sla_resolution_minutes: int = Field(gt=0, le=43200)


class ServiceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None
    owner_id: str | None = None
    criticality: Criticality | None = None
    sla_response_minutes: int | None = Field(default=None, gt=0, le=10080)
    sla_resolution_minutes: int | None = Field(default=None, gt=0, le=43200)


class ServiceRead(BaseModel):
    id: str
    tenant_id: str
    name: str
    description: str | None
    owner_id: str
    criticality: Criticality
    sla_response_minutes: int
    sla_resolution_minutes: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
