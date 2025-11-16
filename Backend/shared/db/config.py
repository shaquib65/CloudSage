"""Database configuration helpers."""

import os
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """Database configuration settings."""

    database_url: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    def __init__(self, **kwargs):
        """Initialize settings, preferring DATABASE_URL from environment."""
        super().__init__(**kwargs)
        # Explicitly check environment variable
        if not self.database_url:
            self.database_url = os.getenv("DATABASE_URL")


_db_settings: Optional[DatabaseSettings] = None


def get_database_url() -> str:
    """
    Get the database URL from environment variables.

    Returns:
        Database URL string in format: postgresql+psycopg://user:password@host:port/dbname

    Raises:
        ValueError: If DATABASE_URL is not set in environment.
    """
    global _db_settings

    if _db_settings is None:
        _db_settings = DatabaseSettings()

    url = _db_settings.database_url or os.getenv("DATABASE_URL")

    if not url:
        raise ValueError(
            "DATABASE_URL environment variable is not set. "
            "Expected format: postgresql+psycopg://user:password@host:port/dbname"
        )

    return url

