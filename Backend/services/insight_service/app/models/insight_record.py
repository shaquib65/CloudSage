"""ORM model and Pydantic schemas for insight records."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel
from sqlalchemy import JSON, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from shared.db.base import Base
from shared.utils.time import utc_now


class InsightRecord(Base):
    """ORM model for insight records."""

    __tablename__ = "insights"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    anomaly_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), nullable=False, unique=True, index=True
    )
    generated_at_utc: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), nullable=False, index=True
    )
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    root_cause_hypothesis: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    recommended_actions: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    llm_model: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(20), nullable=False)
    raw_context: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), default=utc_now, nullable=False
    )


class InsightRead(BaseModel):
    """Pydantic schema for reading an insight record."""

    id: UUID
    anomaly_id: UUID
    generated_at_utc: datetime
    summary: str
    root_cause_hypothesis: list[str]
    recommended_actions: list[str]
    llm_model: str
    prompt_version: str
    raw_context: dict[str, Any] | None
    created_at: datetime

    model_config = {"from_attributes": True}


class InsightListItem(BaseModel):
    """Pydantic schema for insight list items (can be same as InsightRead)."""

    id: UUID
    anomaly_id: UUID
    generated_at_utc: datetime
    summary: str
    root_cause_hypothesis: list[str]
    recommended_actions: list[str]
    llm_model: str
    prompt_version: str
    raw_context: dict[str, Any] | None
    created_at: datetime

    model_config = {"from_attributes": True}

