from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_services: int
    open_incidents: int
    resolved_incidents: int
    sla_breaches: int


class CountBucket(BaseModel):
    key: str
    count: int
