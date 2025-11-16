"""ORM model and Pydantic schemas for anomaly records."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel
from sqlalchemy import JSON, Float, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from shared.db.base import Base
from shared.utils.time import utc_now


class AnomalyRecord(Base):
    """ORM model for anomaly records."""

    __tablename__ = "anomalies"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    detected_at_utc: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, index=True
    )
    window_start_utc: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True), nullable=True
    )
    window_end_utc: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True), nullable=True
    )
    service_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    endpoint: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    environment: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    metric_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    observed_value: Mapped[float] = mapped_column(Float, nullable=False)
    expected_value: Mapped[float] = mapped_column(Float, nullable=False)
    units: Mapped[str] = mapped_column(String(20), nullable=False)
    anomaly_score: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    algorithm: Mapped[str] = mapped_column(String(50), nullable=False)
    supporting_stats: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    tags: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=utc_now, nullable=False
    )

    # Composite index for common query patterns
    __table_args__ = (
        Index(
            "idx_anomalies_service_endpoint_detected",
            "service_name",
            "endpoint",
            "detected_at_utc",
        ),
    )


class AnomalyRead(BaseModel):
    """Pydantic schema for reading an anomaly record."""

    id: UUID
    detected_at_utc: datetime
    window_start_utc: datetime | None
    window_end_utc: datetime | None
    service_name: str
    endpoint: str
    environment: str
    metric_type: str
    observed_value: float
    expected_value: float
    units: str
    anomaly_score: float
    severity: str
    algorithm: str
    supporting_stats: dict[str, Any] | None
    tags: dict[str, Any] | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AnomalyListItem(BaseModel):
    """Pydantic schema for anomaly list items (can be same as AnomalyRead)."""

    id: UUID
    detected_at_utc: datetime
    window_start_utc: datetime | None
    window_end_utc: datetime | None
    service_name: str
    endpoint: str
    environment: str
    metric_type: str
    observed_value: float
    expected_value: float
    units: str
    anomaly_score: float
    severity: str
    algorithm: str
    supporting_stats: dict[str, Any] | None
    tags: dict[str, Any] | None
    created_at: datetime

    model_config = {"from_attributes": True}

