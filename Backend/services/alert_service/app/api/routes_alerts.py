"""API routes for alert service."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.alert_record import AlertListItem, AlertRead, AlertRecord
from .deps import get_db, get_logger_dep, get_settings_dep

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/recent", response_model=list[AlertListItem])
async def get_recent_alerts(
    severity: Optional[str] = Query(None, description="Filter by severity"),
    limit: int = Query(50, ge=1, le=500, description="Maximum number of results"),
    db: AsyncSession = Depends(get_db),
) -> list[AlertListItem]:
    """
    Get recent alerts with optional filtering.

    Args:
        severity: Filter by severity (low, medium, high, critical)
        limit: Maximum number of results (1-500)
        db: Database session

    Returns:
        List of recent alerts, ordered by created_at_utc descending
    """
    query = select(AlertRecord)

    if severity:
        query = query.where(AlertRecord.severity == severity)

    query = query.order_by(AlertRecord.created_at_utc.desc()).limit(limit)

    result = await db.execute(query)
    alerts = result.scalars().all()
    return [AlertListItem.model_validate(alert) for alert in alerts]


@router.get("/{id}", response_model=AlertRead)
async def get_alert(
    id: UUID,
    db: AsyncSession = Depends(get_db),
) -> AlertRead:
    """
    Get a specific alert by ID.

    Args:
        id: Alert UUID
        db: Database session

    Returns:
        Alert details

    Raises:
        HTTPException: 404 if not found
    """
    result = await db.execute(select(AlertRecord).where(AlertRecord.id == id))
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=404, detail=f"Alert with id {id} not found")

    return AlertRead.model_validate(alert)

