"""API routes for proxying to anomaly service."""

from typing import Any, Optional
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException, Query

from ..core.config import get_settings

router = APIRouter(prefix="/anomalies", tags=["anomalies"])

_anomaly_client: httpx.AsyncClient | None = None


def get_anomaly_client() -> httpx.AsyncClient:
    """Get or create HTTP client for anomaly service."""
    global _anomaly_client
    if _anomaly_client is None:
        settings = get_settings()
        base_url = settings.anomaly_service_base_url
        _anomaly_client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
    return _anomaly_client


@router.get("/recent")
async def get_recent_anomalies(
    service_name: Optional[str] = Query(None),
    endpoint: Optional[str] = Query(None),
    environment: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=500),
) -> list[dict[str, Any]]:
    """Get recent anomalies."""
    client = get_anomaly_client()
    params: dict[str, Any] = {"limit": limit}
    if service_name:
        params["service_name"] = service_name
    if endpoint:
        params["endpoint"] = endpoint
    if environment:
        params["environment"] = environment
    if severity:
        params["severity"] = severity

    try:
        response = await client.get("/anomalies/recent", params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch anomalies: {str(e)}")


@router.get("/{id}")
async def get_anomaly(id: UUID) -> dict[str, Any]:
    """Get an anomaly by ID."""
    client = get_anomaly_client()
    try:
        response = await client.get(f"/anomalies/{id}")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Anomaly {id} not found")
        raise HTTPException(status_code=500, detail=f"Failed to fetch anomaly: {str(e)}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch anomaly: {str(e)}")

