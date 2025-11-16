"""Monitored API ORM model and Pydantic schemas."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator
from sqlalchemy import JSON, Boolean, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from shared.db.base import Base
from shared.utils.time import utc_now


class MonitoredAPI(Base):
    """ORM model for monitored APIs."""

    __tablename__ = "monitored_apis"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    service_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    endpoint: Mapped[str] = mapped_column(Text, nullable=False)
    environment: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    http_method: Mapped[str] = mapped_column(String(10), nullable=False)
    headers: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    body_template: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    probe_interval_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    timeout_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    domain: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        default=utc_now, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=utc_now,
        onupdate=utc_now,
        server_default=func.now(),
        nullable=False,
    )


class MonitoredAPICreate(BaseModel):
    """Pydantic schema for creating a monitored API."""

    service_name: str = Field(..., min_length=1, max_length=255)
    endpoint: str = Field(..., min_length=1)
    environment: str = Field(..., min_length=1, max_length=50)
    url: str = Field(..., min_length=1)
    http_method: str = Field(..., min_length=1, max_length=10)
    headers: dict[str, Any] | None = None
    body_template: dict[str, Any] | None = None
    probe_interval_seconds: int = Field(..., gt=0)
    timeout_ms: int = Field(..., gt=0)
    domain: str = Field(..., min_length=1, max_length=50)
    category: str = Field(..., min_length=1, max_length=50)
    is_active: bool = True

    @field_validator("http_method")
    @classmethod
    def validate_http_method(cls, v: str) -> str:
        """Validate HTTP method."""
        valid_methods = {"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"}
        if v.upper() not in valid_methods:
            raise ValueError(f"Invalid HTTP method: {v}")
        return v.upper()


class MonitoredAPIUpdate(BaseModel):
    """Pydantic schema for updating a monitored API."""

    service_name: str | None = Field(None, min_length=1, max_length=255)
    endpoint: str | None = Field(None, min_length=1)
    environment: str | None = Field(None, min_length=1, max_length=50)
    url: str | None = Field(None, min_length=1)
    http_method: str | None = Field(None, min_length=1, max_length=10)
    headers: dict[str, Any] | None = None
    body_template: dict[str, Any] | None = None
    probe_interval_seconds: int | None = Field(None, gt=0)
    timeout_ms: int | None = Field(None, gt=0)
    domain: str | None = Field(None, min_length=1, max_length=50)
    category: str | None = Field(None, min_length=1, max_length=50)
    is_active: bool | None = None

    @field_validator("http_method")
    @classmethod
    def validate_http_method(cls, v: str | None) -> str | None:
        """Validate HTTP method."""
        if v is None:
            return v
        valid_methods = {"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"}
        if v.upper() not in valid_methods:
            raise ValueError(f"Invalid HTTP method: {v}")
        return v.upper()


class MonitoredAPIRead(BaseModel):
    """Pydantic schema for reading a monitored API."""

    id: UUID
    service_name: str
    endpoint: str
    environment: str
    url: str
    http_method: str
    headers: dict[str, Any] | None
    body_template: dict[str, Any] | None
    probe_interval_seconds: int
    timeout_ms: int
    domain: str
    category: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

