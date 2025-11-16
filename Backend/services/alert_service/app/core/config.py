"""Service configuration using pydantic-settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from shared.db.config import get_database_url


class AlertServiceSettings(BaseSettings):
    """Application settings loaded from environment variables."""

    cloudsage_env: str = "local"
    service_name: str = "alert-service"
    database_url: str | None = None
    kafka_bootstrap_servers: str
    anomalies_topic: str = "anomalies.detected"
    alerts_topic: str = "alerts.sent"
    kafka_consumer_group_id: str = "alert-service-consumer"
    config_service_base_url: str
    slack_webhook_url: str | None = None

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
def get_settings() -> AlertServiceSettings:
    """
    Get cached settings instance.

    Returns:
        AlertServiceSettings instance
    """
    return AlertServiceSettings()

