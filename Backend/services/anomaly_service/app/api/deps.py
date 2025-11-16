"""FastAPI dependencies for anomaly service."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from shared.db.session import get_async_session
from shared.utils.logging import get_logger

from ..core.config import AnomalyServiceSettings, get_settings

logger = get_logger("anomaly-service")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get an async database session.

    Yields:
        AsyncSession instance
    """
    async for session in get_async_session():
        yield session


def get_settings_dep() -> AnomalyServiceSettings:
    """
    Dependency to get settings instance.

    Returns:
        AnomalyServiceSettings instance
    """
    return get_settings()


def get_logger_dep():
    """
    Dependency to get a logger instance.

    Returns:
        Logger instance
    """
    return logger

