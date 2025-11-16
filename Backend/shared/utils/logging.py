"""Logging utilities for CloudSage services."""

import sys
from typing import Optional

from loguru import logger


def get_logger(name: str, level: str = "INFO") -> logger:
    """
    Get a configured logger instance for a service or module.

    Args:
        name: Logger name (typically __name__)
        level: Log level (default: INFO)

    Returns:
        Configured loguru logger instance

    Example:
        ```python
        from shared.utils.logging import get_logger

        logger = get_logger(__name__)
        logger.info("Service started")
        ```
    """
    # Remove default handler if it exists
    logger.remove()

    # Add console handler with formatting
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=level,
        colorize=True,
    )

    # Return a logger bound to the given name
    return logger.bind(name=name)

