"""Health check routes for gateway service."""

from fastapi import APIRouter, Depends

from ..core.config import GatewayServiceSettings
from .deps import get_settings_dep

router = APIRouter(prefix="", tags=["health"])


@router.get("/health")
async def health_check(
    settings: GatewayServiceSettings = Depends(get_settings_dep),
) -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Health status information
    """
    return {
        "status": "ok",
        "service": settings.service_name,
    }

