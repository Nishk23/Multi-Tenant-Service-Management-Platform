from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AuditLogRead(BaseModel):
    id: str
    tenant_id: str
    actor_user_id: str
    action: str
    entity_type: str
    entity_id: str
    metadata: dict[str, Any] = Field(alias="metadata_")
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)
