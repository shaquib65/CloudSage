"""API routes for proxying to config service (alert rules)."""

from typing import Any, Optional
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException, Query

from ..core.config import get_settings

router = APIRouter(prefix="/alert-rules", tags=["alert-rules"])

_config_client: httpx.AsyncClient | None = None


def get_config_client() -> httpx.AsyncClient:
    """Get or create HTTP client for config service."""
    global _config_client
    if _config_client is None:
        settings = get_settings()
        base_url = settings.config_service_base_url
        _config_client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
    return _config_client


@router.get("")
async def list_alert_rules(
    service_name: Optional[str] = Query(None),
    metric_type: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
) -> list[dict[str, Any]]:
    """List alert rules."""
    client = get_config_client()
    params: dict[str, Any] = {}
    if service_name:
        params["service_name"] = service_name
    if metric_type:
        params["metric_type"] = metric_type
    if is_active is not None:
        params["is_active"] = str(is_active).lower()

    try:
        response = await client.get("/alert-rules", params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch alert rules: {str(e)}")


@router.get("/{id}")
async def get_alert_rule(id: UUID) -> dict[str, Any]:
    """Get an alert rule by ID."""
    client = get_config_client()
    try:
        response = await client.get(f"/alert-rules/{id}")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Alert rule {id} not found")
        raise HTTPException(status_code=500, detail=f"Failed to fetch alert rule: {str(e)}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch alert rule: {str(e)}")


@router.post("", status_code=201)
async def create_alert_rule(rule_data: dict[str, Any]) -> dict[str, Any]:
    """Create a new alert rule."""
    client = get_config_client()
    try:
        response = await client.post("/alert-rules", json=rule_data)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to create alert rule: {str(e)}")


@router.patch("/{id}")
async def update_alert_rule(id: UUID, rule_data: dict[str, Any]) -> dict[str, Any]:
    """Update an alert rule."""
    client = get_config_client()
    try:
        response = await client.patch(f"/alert-rules/{id}", json=rule_data)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Alert rule {id} not found")
        raise HTTPException(status_code=500, detail=f"Failed to update alert rule: {str(e)}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to update alert rule: {str(e)}")


@router.delete("/{id}", status_code=204)
async def delete_alert_rule(id: UUID) -> None:
    """Delete an alert rule."""
    client = get_config_client()
    try:
        response = await client.delete(f"/alert-rules/{id}")
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Alert rule {id} not found")
        raise HTTPException(status_code=500, detail=f"Failed to delete alert rule: {str(e)}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete alert rule: {str(e)}")

