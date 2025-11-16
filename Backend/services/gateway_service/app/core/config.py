"""Service configuration using pydantic-settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from shared.db.config import get_database_url


class GatewayServiceSettings(BaseSettings):
    """Application settings loaded from environment variables."""

    cloudsage_env: str = "local"
    service_name: str = "gateway-service"
    database_url: str | None = None
    config_service_base_url: str = "http://config-service:8001"
    metrics_service_base_url: str = "http://metrics-service:8003"
    anomaly_service_base_url: str = "http://anomaly-service:8004"
    alert_service_base_url: str = "http://alert-service:8005"
    insight_service_base_url: str = "http://insight-service:8006"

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
def get_settings() -> GatewayServiceSettings:
    """
    Get cached settings instance.

    Returns:
        GatewayServiceSettings instance
    """
    return GatewayServiceSettings()

