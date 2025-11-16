"""API routes for proxying to probe service."""

import httpx
from fastapi import APIRouter, HTTPException

from ..core.config import get_settings

router = APIRouter(prefix="/probe", tags=["probe"])

_probe_client: httpx.AsyncClient | None = None


def get_probe_client() -> httpx.AsyncClient:
    """Get or create HTTP client for probe service."""
    global _probe_client
    if _probe_client is None:
        settings = get_settings()
        base_url = "http://probe-service:8002"
        _probe_client = httpx.AsyncClient(base_url=base_url, timeout=30.0)
    return _probe_client


@router.post("/reload-config")
async def reload_probe_config() -> dict:
    """Reload probe service configuration from config service."""
    client = get_probe_client()
    try:
        response = await client.post("/probe/reload-config")
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        raise HTTPException(status_code=500, detail=f"Failed to reload probe config: {str(e)}")

