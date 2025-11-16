"""ORM model and Pydantic schemas for API metrics."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field
from sqlalchemy import JSON, Boolean, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from shared.db.base import Base
from shared.utils.time import utc_now


class ApiMetric(Base):
    """ORM model for API metrics."""

    __tablename__ = "api_metrics"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    timestamp_utc: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, index=True
    )
    service_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    endpoint: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    environment: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    region: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status_code: Mapped[int] = mapped_column(Integer, nullable=False)
    success: Mapped[bool] = mapped_column(Boolean, nullable=False, index=True)
    latency_ms: Mapped[int] = mapped_column(Integer, nullable=False)
    probe_id: Mapped[UUID | None] = mapped_column(PG_UUID(as_uuid=True), nullable=True)
    tags: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=utc_now, nullable=False
    )

    # Composite index for common query patterns
    __table_args__ = (
        Index(
            "idx_api_metrics_service_endpoint_timestamp",
            "service_name",
            "endpoint",
            "timestamp_utc",
        ),
    )


class ApiMetricRead(BaseModel):
    """Pydantic schema for reading an API metric."""

    id: UUID
    timestamp_utc: datetime
    service_name: str
    endpoint: str
    environment: str
    region: str | None
    status_code: int
    success: bool
    latency_ms: int
    probe_id: UUID | None
    tags: dict[str, Any] | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ApiMetricListItem(BaseModel):
    """Pydantic schema for API metric list items (can be same as ApiMetricRead)."""

    id: UUID
    timestamp_utc: datetime
    service_name: str
    endpoint: str
    environment: str
    region: str | None
    status_code: int
    success: bool
    latency_ms: int
    probe_id: UUID | None
    tags: dict[str, Any] | None
    created_at: datetime

    model_config = {"from_attributes": True}


class MetricsSummary(BaseModel):
    """Pydantic schema for aggregate metrics summary."""

    count: int = Field(..., description="Total number of metrics in the window")
    avg_latency_ms: float = Field(..., description="Average latency in milliseconds")
    p95_latency_ms: float | None = Field(
        None, description="95th percentile latency in milliseconds"
    )
    error_rate: float = Field(..., description="Error rate as a fraction (0.0 to 1.0)")

