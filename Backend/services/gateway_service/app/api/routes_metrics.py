"""API routes for proxying to metrics service."""

from typing import Any, Optional

import httpx
from fastapi import APIRouter, HTTPException, Query

from ..core.config import get_settings

router = APIRouter(prefix="/metrics", tags=["metrics"])

_metrics_client: httpx.AsyncClient | None = None


def get_metrics_client() -> httpx.AsyncClient:
    """Get or create HTTP client for metrics service."""
    global _metrics_client
    if _metrics_client is None:
        settings = get_settings()
        base_url = settings.metrics_service_base_url
        _metrics_client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
    return _metrics_client


@router.get("/recent")
async def get_recent_metrics(
    service_name: Optional[str] = Query(None),
    endpoint: Optional[str] = Query(None),
    environment: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
) -> list[dict[str, Any]]:
    """Get recent metrics."""
    client = get_metrics_client()
    params: dict[str, Any] = {"limit": limit}
    if service_name:
        params["service_name"] = service_name
    if endpoint:
        params["endpoint"] = endpoint
    if environment:
        params["environment"] = environment

    try:
        response = await client.get("/metrics/recent", params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch metrics: {str(e)}")


@router.get("/summary")
async def get_metrics_summary(
    service_name: str = Query(...),
    endpoint: str = Query(...),
    environment: str = Query(...),
    window_minutes: int = Query(60, ge=1, le=1440),
) -> dict[str, Any]:
    """Get metrics summary."""
    client = get_metrics_client()
    params = {
        "service_name": service_name,
        "endpoint": endpoint,
        "environment": environment,
        "window_minutes": window_minutes,
    }

    try:
        response = await client.get("/metrics/summary", params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch metrics summary: {str(e)}")

