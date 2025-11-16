"""Alert Rule ORM model and Pydantic schemas."""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator
from sqlalchemy import JSON, Boolean, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.db.base import Base
from shared.models.events import Severity
from shared.utils.time import utc_now


class AlertRule(Base):
    """ORM model for alert rules."""

    __tablename__ = "alert_rules"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    service_name: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    endpoint: Mapped[str | None] = mapped_column(Text, nullable=True)
    metric_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    min_severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    channels: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    cooldown_seconds: Mapped[int] = mapped_column(Integer, default=300, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        default=utc_now, onupdate=utc_now, nullable=False
    )


class MinSeverity(str, Enum):
    """Minimum severity levels for alert rules."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AlertRuleCreate(BaseModel):
    """Pydantic schema for creating an alert rule."""

    service_name: str | None = Field(None, max_length=255)
    endpoint: str | None = None
    metric_type: str = Field(..., min_length=1, max_length=50)
    min_severity: MinSeverity = Field(...)
    channels: list[str] = Field(..., min_length=1)
    cooldown_seconds: int = Field(default=300, ge=0)
    is_active: bool = True

    @field_validator("channels")
    @classmethod
    def validate_channels(cls, v: list[str]) -> list[str]:
        """Validate channels list is non-empty."""
        if not v:
            raise ValueError("channels must be a non-empty list")
        return v


class AlertRuleUpdate(BaseModel):
    """Pydantic schema for updating an alert rule."""

    service_name: str | None = Field(None, max_length=255)
    endpoint: str | None = None
    metric_type: str | None = Field(None, min_length=1, max_length=50)
    min_severity: MinSeverity | None = None
    channels: list[str] | None = None
    cooldown_seconds: int | None = Field(None, ge=0)
    is_active: bool | None = None

    @field_validator("channels")
    @classmethod
    def validate_channels(cls, v: list[str] | None) -> list[str] | None:
        """Validate channels list is non-empty if provided."""
        if v is not None and not v:
            raise ValueError("channels must be a non-empty list if provided")
        return v


class AlertRuleRead(BaseModel):
    """Pydantic schema for reading an alert rule."""

    id: UUID
    service_name: str | None
    endpoint: str | None
    metric_type: str
    min_severity: str
    channels: list[str]
    cooldown_seconds: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

