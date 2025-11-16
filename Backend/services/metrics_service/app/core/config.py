"""Service configuration using pydantic-settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from shared.db.config import get_database_url


class MetricsServiceSettings(BaseSettings):
    """Application settings loaded from environment variables."""

    cloudsage_env: str = "local"
    service_name: str = "metrics-service"
    database_url: str | None = None
    kafka_bootstrap_servers: str
    probe_metrics_topic: str = "probe.metrics.raw"
    kafka_consumer_group_id: str = "metrics-service-consumer"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    def __init__(self, **kwargs):
        """Initialize settings, preferring DATABASE_URL from environment."""
        super().__init__(**kwargs)
        # If database_url not set, try to get from shared helper
        if not self.database_url:
            try:
                self.database_url = get_database_url()
            except ValueError:
                # Will be handled when actually connecting
                pass


@lru_cache()
def get_settings() -> MetricsServiceSettings:
    """
    Get cached settings instance.

    Returns:
        MetricsServiceSettings instance
    """
    return MetricsServiceSettings()

