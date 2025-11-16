"""API routes for anomalies in metrics service."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.api_metric import ApiMetric, ApiMetricRead
from .deps import get_db, get_logger_dep

router = APIRouter(prefix="/anomalies", tags=["anomalies"])


@router.get("/recent", response_model=list[ApiMetricRead])
async def get_recent_anomalies(
    service_name: Optional[str] = Query(default=None, description="Filter by service name"),
    environment: Optional[str] = Query(default=None, description="Filter by environment"),
    limit: int = Query(default=50, ge=1, le=500, description="Maximum number of results"),
    db: AsyncSession = Depends(get_db),
    logger=Depends(get_logger_dep),
) -> list[ApiMetricRead]:
    """
    Get recent anomalous metrics.

    An anomaly is defined as any ApiMetric where:
    - success == False
    OR
    - tags JSON contains a non-null "error" key.

    Args:
        service_name: Filter by service name
        environment: Filter by environment
        limit: Maximum number of results (1-500)
        db: Database session
        logger: Logger instance

    Returns:
        List of recent anomalous metrics, ordered by timestamp descending
    """
    query = select(ApiMetric)

    # Filter for potential anomalies: success == False OR tags is not null
    # We'll do final filtering in Python to check for "error" key
    from sqlalchemy import or_

    query = query.where(
        or_(
            ApiMetric.success == False,  # noqa: E712
            ApiMetric.tags.isnot(None),  # Include rows with tags (might have error key)
        )
    )

    # Apply optional filters
    if service_name:
        query = query.where(ApiMetric.service_name == service_name)
    if environment:
        query = query.where(ApiMetric.environment == environment)

    # Order and limit (fetch more than needed, then filter)
    query = query.order_by(ApiMetric.timestamp_utc.desc()).limit(limit * 2)

    result = await db.execute(query)
    metrics = result.scalars().all()

    # Filter for actual anomalies: success == False OR tags contains non-null "error" key
    anomalous_metrics = []
    for metric in metrics:
        if not metric.success:
            anomalous_metrics.append(metric)
        elif metric.tags and "error" in metric.tags and metric.tags.get("error") is not None:
            anomalous_metrics.append(metric)

        # Stop once we have enough
        if len(anomalous_metrics) >= limit:
            break

    logger.info(f"Found {len(anomalous_metrics)} anomalous metrics")

    return [ApiMetricRead.model_validate(metric) for metric in anomalous_metrics]

