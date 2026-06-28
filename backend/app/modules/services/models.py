from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, IdMixin, TimestampMixin
from app.modules.services.enums import Criticality

if TYPE_CHECKING:
    from app.modules.incidents.models import Incident
    from app.modules.tenants.models import Tenant
    from app.modules.users.models import User


class BusinessService(IdMixin, TimestampMixin, Base):
    __tablename__ = "business_services"

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False)
    criticality: Mapped[Criticality] = mapped_column(Enum(Criticality, name="criticality"), nullable=False)
    sla_response_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    sla_resolution_minutes: Mapped[int] = mapped_column(Integer, nullable=False)

    tenant: Mapped["Tenant"] = relationship(back_populates="services")
    owner: Mapped["User"] = relationship(back_populates="owned_services", foreign_keys=[owner_id])
    incidents: Mapped[list["Incident"]] = relationship(back_populates="service", cascade="all, delete-orphan")
