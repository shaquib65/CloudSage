"""API routes for proxying to insight service."""

from typing import Any
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException, Query

from ..core.config import get_settings

router = APIRouter(prefix="/insights", tags=["insights"])

_insight_client: httpx.AsyncClient | None = None


def get_insight_client() -> httpx.AsyncClient:
    """Get or create HTTP client for insight service."""
    global _insight_client
    if _insight_client is None:
        settings = get_settings()
        base_url = settings.insight_service_base_url
        _insight_client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
    return _insight_client


@router.get("/recent")
async def get_recent_insights(
    limit: int = Query(50, ge=1, le=500),
) -> list[dict[str, Any]]:
    """Get recent insights."""
    client = get_insight_client()
    params = {"limit": limit}

    try:
        response = await client.get("/insights/recent", params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch insights: {str(e)}")


@router.get("/by-anomaly/{anomaly_id}")
async def get_insight_by_anomaly(anomaly_id: UUID) -> dict[str, Any]:
    """Get insight for a specific anomaly."""
    client = get_insight_client()
    try:
        response = await client.get(f"/insights/by-anomaly/{anomaly_id}")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(
                status_code=404, detail=f"Insight for anomaly {anomaly_id} not found"
            )
        raise HTTPException(status_code=500, detail=f"Failed to fetch insight: {str(e)}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch insight: {str(e)}")

