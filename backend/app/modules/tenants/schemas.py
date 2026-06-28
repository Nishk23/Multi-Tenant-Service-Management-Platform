from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TenantRead(BaseModel):
    id: str
    name: str
    slug: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
