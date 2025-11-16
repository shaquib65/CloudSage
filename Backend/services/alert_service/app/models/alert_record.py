"""ORM model and Pydantic schemas for alert records."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel
from sqlalchemy import JSON, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from shared.db.base import Base
from shared.utils.time import utc_now


class AlertRecord(Base):
    """ORM model for alert records."""

    __tablename__ = "alerts"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    anomaly_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False, index=True)
    created_at_utc: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, index=True
    )
    severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    channels: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    short_message: Mapped[str] = mapped_column(Text, nullable=False)
    details_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    targets: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=utc_now, nullable=False
    )


class AlertRead(BaseModel):
    """Pydantic schema for reading an alert record."""

    id: UUID
    anomaly_id: UUID
    created_at_utc: datetime
    severity: str
    channels: list[str]
    status: str
    title: str
    short_message: str
    details_url: str | None
    targets: dict[str, Any] | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertListItem(BaseModel):
    """Pydantic schema for alert list items (can be same as AlertRead)."""

    id: UUID
    anomaly_id: UUID
    created_at_utc: datetime
    severity: str
    channels: list[str]
    status: str
    title: str
    short_message: str
    details_url: str | None
    targets: dict[str, Any] | None
    created_at: datetime

    model_config = {"from_attributes": True}

