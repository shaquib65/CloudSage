"""API routes for anomaly service."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.anomaly_record import AnomalyListItem, AnomalyRead, AnomalyRecord
from .deps import get_db, get_logger_dep, get_settings_dep

router = APIRouter(prefix="/anomalies", tags=["anomalies"])


@router.get("/recent", response_model=list[AnomalyListItem])
async def get_recent_anomalies(
    service_name: Optional[str] = Query(None, description="Filter by service name"),
    endpoint: Optional[str] = Query(None, description="Filter by endpoint"),
    environment: Optional[str] = Query(None, description="Filter by environment"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    limit: int = Query(50, ge=1, le=500, description="Maximum number of results"),
    db: AsyncSession = Depends(get_db),
) -> list[AnomalyListItem]:
    """
    Get recent anomalies with optional filtering.

    Args:
        service_name: Filter by service name
        endpoint: Filter by endpoint
        environment: Filter by environment
        severity: Filter by severity (low, medium, high, critical)
        limit: Maximum number of results (1-500)
        db: Database session

    Returns:
        List of recent anomalies, ordered by detected_at_utc descending
    """
    query = select(AnomalyRecord)

    if service_name:
        query = query.where(AnomalyRecord.service_name == service_name)
    if endpoint:
        query = query.where(AnomalyRecord.endpoint == endpoint)
    if environment:
        query = query.where(AnomalyRecord.environment == environment)
    if severity:
        query = query.where(AnomalyRecord.severity == severity)

    query = query.order_by(AnomalyRecord.detected_at_utc.desc()).limit(limit)

    result = await db.execute(query)
    anomalies = result.scalars().all()
    return [AnomalyListItem.model_validate(anomaly) for anomaly in anomalies]


@router.get("/{id}", response_model=AnomalyRead)
async def get_anomaly(
    id: UUID,
    db: AsyncSession = Depends(get_db),
) -> AnomalyRead:
    """
    Get a specific anomaly by ID.

    Args:
        id: Anomaly UUID
        db: Database session

    Returns:
        Anomaly details

    Raises:
        HTTPException: 404 if not found
    """
    result = await db.execute(select(AnomalyRecord).where(AnomalyRecord.id == id))
    anomaly = result.scalar_one_or_none()

    if not anomaly:
        raise HTTPException(status_code=404, detail=f"Anomaly with id {id} not found")

    return AnomalyRead.model_validate(anomaly)

