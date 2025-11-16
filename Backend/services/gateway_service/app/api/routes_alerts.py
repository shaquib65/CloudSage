"""API routes for proxying to alert service."""

from typing import Any, Optional
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException, Query

from ..core.config import get_settings

router = APIRouter(prefix="/alerts", tags=["alerts"])

_alert_client: httpx.AsyncClient | None = None


def get_alert_client() -> httpx.AsyncClient:
    """Get or create HTTP client for alert service."""
    global _alert_client
    if _alert_client is None:
        settings = get_settings()
        base_url = settings.alert_service_base_url
        _alert_client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
    return _alert_client


@router.get("/recent")
async def get_recent_alerts(
    severity: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
) -> list[dict[str, Any]]:
    """Get recent alerts."""
    client = get_alert_client()
    params: dict[str, Any] = {"limit": limit}
    if severity:
        params["severity"] = severity

    try:
        response = await client.get("/alerts/recent", params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch alerts: {str(e)}")


@router.get("/{id}")
async def get_alert(id: UUID) -> dict[str, Any]:
    """Get an alert by ID."""
    client = get_alert_client()
    try:
        response = await client.get(f"/alerts/{id}")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Alert {id} not found")
        raise HTTPException(status_code=500, detail=f"Failed to fetch alert: {str(e)}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch alert: {str(e)}")

