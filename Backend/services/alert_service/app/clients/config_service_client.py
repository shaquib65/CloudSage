"""HTTP client for config service."""

from uuid import UUID

import httpx
from pydantic import BaseModel

from ..core.config import AlertServiceSettings, get_settings
from shared.utils.logging import get_logger

logger = get_logger(__name__)


class AlertRuleRemote(BaseModel):
    """Pydantic model for alert rule from config service."""

    id: UUID
    service_name: str | None
    endpoint: str | None
    metric_type: str
    min_severity: str
    channels: list[str]
    cooldown_seconds: int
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


async def fetch_active_alert_rules() -> list[AlertRuleRemote]:
    """
    Fetch active alert rules from config service.

    Returns:
        List of active alert rules

    Raises:
        httpx.HTTPError: If the request fails
    """
    client = get_config_service_client()
    settings = get_settings()

    try:
        response = await client.get(
            "/alert-rules",
            params={"is_active": "true"},
        )
        response.raise_for_status()
        data = response.json()
        rules = [AlertRuleRemote.model_validate(rule) for rule in data]
        logger.info(f"Fetched {len(rules)} active alert rules from config service")
        return rules
    except httpx.HTTPError as e:
        logger.error(f"Failed to fetch alert rules from config service: {e}")
        raise

