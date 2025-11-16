"""API routes for metrics service."""

from datetime import timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.utils.time import utc_now

from ..core.config import MetricsServiceSettings
from ..models.api_metric import ApiMetric, ApiMetricListItem, MetricsSummary
from .deps import get_db, get_logger_dep, get_settings_dep

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/health")
async def health_check(
    settings: MetricsServiceSettings = Depends(get_settings_dep),
) -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Health status information
    """
    return {
        "status": "ok",
        "service": settings.service_name,
    }


@router.get("/recent", response_model=list[ApiMetricListItem])
async def get_recent_metrics(
    service_name: Optional[str] = Query(None, description="Filter by service name"),
    endpoint: Optional[str] = Query(None, description="Filter by endpoint"),
    environment: Optional[str] = Query(None, description="Filter by environment"),
    limit: int = Query(50, ge=1, le=500, description="Maximum number of results"),
    db: AsyncSession = Depends(get_db),
) -> list[ApiMetricListItem]:
    """
    Get recent API metrics with optional filtering.

    Args:
        service_name: Filter by service name
        endpoint: Filter by endpoint
        environment: Filter by environment
        limit: Maximum number of results (1-500)
        db: Database session

    Returns:
        List of recent API metrics, ordered by timestamp descending
    """
    query = select(ApiMetric)

    if service_name:
        query = query.where(ApiMetric.service_name == service_name)
    if endpoint:
        query = query.where(ApiMetric.endpoint == endpoint)
    if environment:
        query = query.where(ApiMetric.environment == environment)

    query = query.order_by(ApiMetric.timestamp_utc.desc()).limit(limit)

    result = await db.execute(query)
    metrics = result.scalars().all()
    return [ApiMetricListItem.model_validate(metric) for metric in metrics]


@router.get("/summary", response_model=MetricsSummary)
async def get_metrics_summary(
    service_name: str = Query(..., description="Service name (required)"),
    endpoint: str = Query(..., description="Endpoint (required)"),
    environment: str = Query(..., description="Environment (required)"),
    window_minutes: int = Query(60, ge=1, le=1440, description="Time window in minutes"),
    db: AsyncSession = Depends(get_db),
) -> MetricsSummary:
    """
    Get aggregate metrics summary for a specific service/endpoint over a time window.

    Args:
        service_name: Service name (required)
        endpoint: Endpoint (required)
        environment: Environment (required)
        window_minutes: Time window in minutes (default: 60, max: 1440)
        db: Database session

    Returns:
        MetricsSummary with aggregate statistics
    """
    # Calculate window start time (timezone-aware UTC)
    window_start = utc_now() - timedelta(minutes=window_minutes)

    # Build query with filters
    query = select(
        func.count(ApiMetric.id).label("count"),
        func.avg(ApiMetric.latency_ms).label("avg_latency_ms"),
        func.percentile_cont(0.95).within_group(ApiMetric.latency_ms.desc()).label(
            "p95_latency_ms"
        ),
        func.avg((~ApiMetric.success).cast(Integer)).label("error_rate"),
    ).where(
        ApiMetric.service_name == service_name,
        ApiMetric.endpoint == endpoint,
        ApiMetric.environment == environment,
        ApiMetric.timestamp_utc >= window_start,
    )

    result = await db.execute(query)
    row = result.first()

    if row is None or row.count == 0:
        # Return empty summary if no data
        return MetricsSummary(
            count=0,
            avg_latency_ms=0.0,
            p95_latency_ms=None,
            error_rate=0.0,
        )

    return MetricsSummary(
        count=row.count or 0,
        avg_latency_ms=float(row.avg_latency_ms or 0.0),
        p95_latency_ms=float(row.p95_latency_ms) if row.p95_latency_ms is not None else None,
        error_rate=float(row.error_rate or 0.0),
    )

