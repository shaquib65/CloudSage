"""FastAPI dependencies for probe service."""

from uuid import UUID

from pydantic import BaseModel

from ..core.config import ProbeServiceSettings, get_settings
from ..services.prober import Prober
from shared.utils.logging import get_logger

# Global prober instance (initialized in main.py)
_prober: Prober | None = None


def set_prober(prober: Prober) -> None:
    """Set the global prober instance."""
    global _prober
    _prober = prober


def get_prober_dep() -> Prober:
    """
    Dependency to get the prober instance.

    Returns:
        Prober instance

    Raises:
        RuntimeError: If prober is not initialized
    """
    if _prober is None:
        raise RuntimeError("Prober is not initialized")
    return _prober


def get_settings_dep() -> ProbeServiceSettings:
    """
    Dependency to get settings instance.

    Returns:
        ProbeServiceSettings instance
    """
    return get_settings()


def get_logger_dep():
    """
    Dependency to get a logger instance.

    Returns:
        Logger instance
    """
    return get_logger("probe-service")


class ProbeNowRequest(BaseModel):
    """Request body for immediate probe endpoint."""

    monitored_api_id: UUID

