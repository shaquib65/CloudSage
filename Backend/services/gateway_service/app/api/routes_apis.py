"""API routes for proxying to config service (monitored APIs)."""

from typing import Any, Optional
from uuid import UUID

import httpx
from fastapi import APIRouter, HTTPException, Query

from ..core.config import get_settings

router = APIRouter(prefix="/apis", tags=["monitored-apis"])

_config_client: httpx.AsyncClient | None = None


def get_config_client() -> httpx.AsyncClient:
    """Get or create HTTP client for config service."""
    global _config_client
    if _config_client is None:
        settings = get_settings()
        base_url = settings.config_service_base_url or "http://config-service:8001"
        _config_client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
    return _config_client


@router.get("")
async def list_monitored_apis(
    service_name: Optional[str] = Query(None),
    environment: Optional[str] = Query(None),
    domain: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
) -> list[dict[str, Any]]:
    """List monitored APIs."""
    client = get_config_client()
    params = {}
    if service_name:
        params["service_name"] = service_name
    if environment:
        params["environment"] = environment
    if domain:
        params["domain"] = domain
    if category:
        params["category"] = category
    if is_active is not None:
        params["is_active"] = str(is_active).lower()

    try:
        response = await client.get("/apis", params=params)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch APIs: {str(e)}")


@router.get("/{id}")
async def get_monitored_api(id: UUID) -> dict[str, Any]:
    """Get a monitored API by ID."""
    client = get_config_client()
    try:
        response = await client.get(f"/apis/{id}")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Monitored API {id} not found")
        raise HTTPException(status_code=500, detail=f"Failed to fetch API: {str(e)}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch API: {str(e)}")


@router.post("", status_code=201)
async def create_monitored_api(api_data: dict[str, Any]) -> dict[str, Any]:
    """Create a new monitored API."""
    client = get_config_client()
    try:
        response = await client.post("/apis", json=api_data)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to create API: {str(e)}")


@router.patch("/{id}")
async def update_monitored_api(id: UUID, api_data: dict[str, Any]) -> dict[str, Any]:
    """Update a monitored API."""
    client = get_config_client()
    try:
        response = await client.patch(f"/apis/{id}", json=api_data)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Monitored API {id} not found")
        raise HTTPException(status_code=500, detail=f"Failed to update API: {str(e)}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to update API: {str(e)}")


@router.delete("/{id}", status_code=204)
async def delete_monitored_api(id: UUID) -> None:
    """Delete a monitored API."""
    client = get_config_client()
    try:
        response = await client.delete(f"/apis/{id}")
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Monitored API {id} not found")
        raise HTTPException(status_code=500, detail=f"Failed to delete API: {str(e)}")
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete API: {str(e)}")

