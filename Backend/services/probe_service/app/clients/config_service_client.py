"""HTTP client for config service."""

from typing import Any
from uuid import UUID

import httpx
from pydantic import BaseModel

from ..core.config import ProbeServiceSettings, get_settings
from ..utils.logging import get_logger

logger = get_logger(__name__)


class MonitoredAPIBasic(BaseModel):
    """Lightweight Pydantic model for monitored API from config service."""

    id: UUID
    service_name: str
    endpoint: str
    environment: str
    url: str
    http_method: str
    headers: dict[str, Any] | None = None
    body_template: dict[str, Any] | None = None
    probe_interval_seconds: int
    timeout_ms: int
    domain: str
    category: str
    is_active: bool


_config_client: httpx.AsyncClient | None = None


def get_config_service_client() -> httpx.AsyncClient:
    """
    Get or create a singleton AsyncClient for config service.

    Returns:
        httpx.AsyncClient instance
    """
    global _config_client

    if _config_client is None:
        settings = get_settings()
        _config_client = httpx.AsyncClient(
            base_url=settings.config_service_base_url,
            timeout=30.0,
        )
        logger.info(f"Created config service client for {settings.config_service_base_url}")

    return _config_client


async def close_config_service_client() -> None:
    """Close the config service client."""
    global _config_client

    if _config_client is not None:
        await _config_client.aclose()
        _config_client = None
        logger.info("Closed config service client")


async def fetch_active_monitored_apis() -> list[MonitoredAPIBasic]:
    """
    Fetch active monitored APIs from config service.

    Returns:
        List of active monitored APIs

    Raises:
        httpx.HTTPError: If the request fails
    """
    client = get_config_service_client()
    settings = get_settings()

    try:
        response = await client.get(
            "/apis",
            params={"is_active": "true"},
        )
        response.raise_for_status()
        data = response.json()
        apis = [MonitoredAPIBasic.model_validate(api) for api in data]
        logger.info(f"Fetched {len(apis)} active monitored APIs from config service")
        return apis
    except httpx.HTTPError as e:
        logger.error(f"Failed to fetch monitored APIs from config service: {e}")
        raise

