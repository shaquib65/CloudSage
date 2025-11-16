"""API routes for insight service."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.insight_record import InsightListItem, InsightRead, InsightRecord
from .deps import get_db, get_logger_dep, get_settings_dep

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/recent", response_model=list[InsightListItem])
async def get_recent_insights(
    limit: int = Query(50, ge=1, le=500, description="Maximum number of results"),
    db: AsyncSession = Depends(get_db),
) -> list[InsightListItem]:
    """
    Get recent insights.

    Args:
        limit: Maximum number of results (1-500)
        db: Database session

    Returns:
        List of recent insights, ordered by generated_at_utc descending
    """
    query = select(InsightRecord).order_by(InsightRecord.generated_at_utc.desc()).limit(limit)

    result = await db.execute(query)
    insights = result.scalars().all()
    return [InsightListItem.model_validate(insight) for insight in insights]


@router.get("/by-anomaly/{anomaly_id}", response_model=InsightRead)
async def get_insight_by_anomaly(
    anomaly_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> InsightRead:
    """
    Get insight for a specific anomaly.

    Args:
        anomaly_id: Anomaly UUID
        db: Database session

    Returns:
        Insight details

    Raises:
        HTTPException: 404 if not found
    """
    result = await db.execute(
        select(InsightRecord).where(InsightRecord.anomaly_id == anomaly_id)
    )
    insight = result.scalar_one_or_none()

    if not insight:
        raise HTTPException(
            status_code=404, detail=f"Insight for anomaly {anomaly_id} not found"
        )

    return InsightRead.model_validate(insight)

