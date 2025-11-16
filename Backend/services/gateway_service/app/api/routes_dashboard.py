"""Dashboard routes for gateway service."""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from shared.utils.time import utc_now

from .deps import get_db

# Import ORM models from other services
import sys
from pathlib import Path

# Add Backend to path for imports
backend_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(backend_root))

from services.config_service.app.models.monitored_api import MonitoredAPI
from services.metrics_service.app.models.api_metric import ApiMetric
from services.anomaly_service.app.models.anomaly_record import AnomalyRecord
from services.alert_service.app.models.alert_record import AlertRecord
from services.insight_service.app.models.insight_record import InsightRecord

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


# Response schemas
class ServiceWithIssue(BaseModel):
    """Service with recent issues."""

    service_name: str
    endpoint: str
    latest_severity: str


class DashboardOverview(BaseModel):
    """Dashboard overview response."""

    total_monitored_apis: int
    recent_anomalies_count: int
    recent_alerts_count: int
    services_with_issues: list[ServiceWithIssue]


class DashboardAnomalyItem(BaseModel):
    """Anomaly item for dashboard."""

    anomaly_id: str
    detected_at_utc: datetime
    service_name: str
    endpoint: str
    environment: str
    metric_type: str
    observed_value: float
    expected_value: float
    severity: str
    summary: str | None = None


class DashboardAnomaliesResponse(BaseModel):
    """Dashboard anomalies response."""

    items: list[DashboardAnomalyItem]


class EndpointStatus(BaseModel):
    """Endpoint status information."""

    endpoint: str
    environment: str
    last_status_code: int | None
    last_latency_ms: int | None
    last_success: bool | None
    average_latency_ms: float | None
    has_recent_anomaly: bool
    latest_severity: str | None


class ServiceStatusResponse(BaseModel):
    """Service status response."""

    service_name: str
    endpoints: list[EndpointStatus]


def _severity_to_level(severity: str) -> int:
    """Convert severity string to numeric level."""
    severity_map = {
        "low": 0,
        "medium": 1,
        "high": 2,
        "critical": 3,
    }
    return severity_map.get(severity.lower(), 0)


@router.get("/overview", response_model=DashboardOverview)
async def get_dashboard_overview(
    window_minutes: int = Query(60, ge=1, description="Time window in minutes"),
    db: AsyncSession = Depends(get_db),
) -> DashboardOverview:
    """
    Get dashboard overview with high-level summary.

    Args:
        window_minutes: Time window in minutes for recent counts
        db: Database session

    Returns:
        Dashboard overview data
    """
    window_start = utc_now() - timedelta(minutes=window_minutes)

    # Count active monitored APIs
    total_apis_result = await db.execute(
        select(func.count(MonitoredAPI.id)).where(MonitoredAPI.is_active == True)
    )
    total_monitored_apis = total_apis_result.scalar() or 0

    # Count recent anomalies
    recent_anomalies_result = await db.execute(
        select(func.count(AnomalyRecord.id)).where(
            AnomalyRecord.detected_at_utc >= window_start
        )
    )
    recent_anomalies_count = recent_anomalies_result.scalar() or 0

    # Count recent alerts
    recent_alerts_result = await db.execute(
        select(func.count(AlertRecord.id)).where(
            AlertRecord.created_at_utc >= window_start
        )
    )
    recent_alerts_count = recent_alerts_result.scalar() or 0

    # Find services with issues (severity >= medium)
    anomalies_result = await db.execute(
        select(
            AnomalyRecord.service_name,
            AnomalyRecord.endpoint,
            AnomalyRecord.severity,
        )
        .where(
            AnomalyRecord.detected_at_utc >= window_start,
            AnomalyRecord.severity.in_(["medium", "high", "critical"]),
        )
        .order_by(AnomalyRecord.detected_at_utc.desc())
    )
    anomalies = anomalies_result.all()

    # Group by service/endpoint and find highest severity
    services_with_issues_dict: dict[tuple[str, str], str] = {}
    for service_name, endpoint, severity in anomalies:
        key = (service_name, endpoint)
        if key not in services_with_issues_dict:
            services_with_issues_dict[key] = severity
        else:
            # Keep the highest severity
            current_level = _severity_to_level(services_with_issues_dict[key])
            new_level = _severity_to_level(severity)
            if new_level > current_level:
                services_with_issues_dict[key] = severity

    services_with_issues = [
        ServiceWithIssue(
            service_name=service_name,
            endpoint=endpoint,
            latest_severity=severity,
        )
        for (service_name, endpoint), severity in services_with_issues_dict.items()
    ]

    return DashboardOverview(
        total_monitored_apis=total_monitored_apis,
        recent_anomalies_count=recent_anomalies_count,
        recent_alerts_count=recent_alerts_count,
        services_with_issues=services_with_issues,
    )


@router.get("/anomalies", response_model=DashboardAnomaliesResponse)
async def get_dashboard_anomalies(
    service_name: Optional[str] = Query(None, description="Filter by service name"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    limit: int = Query(50, ge=1, le=500, description="Maximum number of results"),
    db: AsyncSession = Depends(get_db),
) -> DashboardAnomaliesResponse:
    """
    Get recent anomalies with optional insights.

    Args:
        service_name: Filter by service name
        severity: Filter by severity
        limit: Maximum number of results
        db: Database session

    Returns:
        List of anomalies with optional insights
    """
    query = select(AnomalyRecord)

    if service_name:
        query = query.where(AnomalyRecord.service_name == service_name)
    if severity:
        query = query.where(AnomalyRecord.severity == severity)

    query = query.order_by(AnomalyRecord.detected_at_utc.desc()).limit(limit)

    result = await db.execute(query)
    anomalies = result.scalars().all()

    # Fetch insights for these anomalies
    anomaly_ids = [anomaly.id for anomaly in anomalies]
    insights_result = await db.execute(
        select(InsightRecord).where(InsightRecord.anomaly_id.in_(anomaly_ids))
    )
    insights = {insight.anomaly_id: insight for insight in insights_result.scalars().all()}

    items = []
    for anomaly in anomalies:
        insight = insights.get(anomaly.id)
        items.append(
            DashboardAnomalyItem(
                anomaly_id=str(anomaly.id),
                detected_at_utc=anomaly.detected_at_utc,
                service_name=anomaly.service_name,
                endpoint=anomaly.endpoint,
                environment=anomaly.environment,
                metric_type=anomaly.metric_type,
                observed_value=anomaly.observed_value,
                expected_value=anomaly.expected_value,
                severity=anomaly.severity,
                summary=insight.summary if insight else None,
            )
        )

    return DashboardAnomaliesResponse(items=items)


@router.get("/service-status", response_model=ServiceStatusResponse)
async def get_service_status(
    service_name: str = Query(..., description="Service name (required)"),
    window_minutes: int = Query(60, ge=1, description="Time window in minutes"),
    db: AsyncSession = Depends(get_db),
) -> ServiceStatusResponse:
    """
    Get status for all endpoints of a service.

    Args:
        service_name: Service name (required)
        window_minutes: Time window in minutes for recent data
        db: Database session

    Returns:
        Service status with endpoint details
    """
    window_start = utc_now() - timedelta(minutes=window_minutes)

    # Get monitored endpoints for this service
    endpoints_result = await db.execute(
        select(MonitoredAPI.endpoint, MonitoredAPI.environment)
        .where(MonitoredAPI.service_name == service_name, MonitoredAPI.is_active == True)
        .distinct()
    )
    endpoint_tuples = endpoints_result.all()
    
    # Get full MonitoredAPI records for each endpoint/environment pair
    monitored_endpoints = []
    for endpoint, environment in endpoint_tuples:
        api_result = await db.execute(
            select(MonitoredAPI)
            .where(
                MonitoredAPI.service_name == service_name,
                MonitoredAPI.endpoint == endpoint,
                MonitoredAPI.environment == environment,
                MonitoredAPI.is_active == True
            )
            .limit(1)
        )
        api = api_result.scalar_one_or_none()
        if api:
            monitored_endpoints.append(api)

    if not monitored_endpoints:
        raise HTTPException(
            status_code=404, detail=f"No active monitored endpoints found for service {service_name}"
        )

    endpoint_statuses = []

    for endpoint_config in monitored_endpoints:
        endpoint = endpoint_config.endpoint
        environment = endpoint_config.environment

        # Get recent metrics for this endpoint
        metrics_result = await db.execute(
            select(ApiMetric)
            .where(
                ApiMetric.service_name == service_name,
                ApiMetric.endpoint == endpoint,
                ApiMetric.environment == environment,
                ApiMetric.timestamp_utc >= window_start,
            )
            .order_by(ApiMetric.timestamp_utc.desc())
        )
        metrics = metrics_result.scalars().all()

        # Get latest metric
        last_metric = metrics[0] if metrics else None

        # Calculate average latency
        if metrics:
            avg_latency_result = await db.execute(
                select(func.avg(ApiMetric.latency_ms)).where(
                    ApiMetric.service_name == service_name,
                    ApiMetric.endpoint == endpoint,
                    ApiMetric.environment == environment,
                    ApiMetric.timestamp_utc >= window_start,
                )
            )
            average_latency_ms = avg_latency_result.scalar()
        else:
            average_latency_ms = None

        # Check for recent anomalies
        anomalies_result = await db.execute(
            select(AnomalyRecord)
            .where(
                AnomalyRecord.service_name == service_name,
                AnomalyRecord.endpoint == endpoint,
                AnomalyRecord.environment == environment,
                AnomalyRecord.detected_at_utc >= window_start,
            )
            .order_by(AnomalyRecord.detected_at_utc.desc())
        )
        recent_anomalies = anomalies_result.scalars().all()

        has_recent_anomaly = len(recent_anomalies) > 0
        latest_severity = recent_anomalies[0].severity if recent_anomalies else None

        endpoint_statuses.append(
            EndpointStatus(
                endpoint=endpoint,
                environment=environment,
                last_status_code=last_metric.status_code if last_metric else None,
                last_latency_ms=last_metric.latency_ms if last_metric else None,
                last_success=last_metric.success if last_metric else None,
                average_latency_ms=float(average_latency_ms) if average_latency_ms else None,
                has_recent_anomaly=has_recent_anomaly,
                latest_severity=latest_severity,
            )
        )

    return ServiceStatusResponse(service_name=service_name, endpoints=endpoint_statuses)

