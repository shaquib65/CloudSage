"""Service configuration using pydantic-settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from shared.db.config import get_database_url


class InsightServiceSettings(BaseSettings):
    """Application settings loaded from environment variables."""

    cloudsage_env: str = "local"
    service_name: str = "insight-service"
    database_url: str | None = None
    kafka_bootstrap_servers: str
    anomalies_topic: str = "anomalies.detected"
    insights_topic: str = "insights.generated"
    kafka_consumer_group_id: str = "insight-service-consumer"
    llm_provider: str = "gemini"
    gemini_api_key: str | None = None
    gemini_model_name: str = "gemini-1.5-flash"
    gemini_api_base_url: str = "https://generativelanguage.googleapis.com/v1beta"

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
def get_settings() -> InsightServiceSettings:
    """
    Get cached settings instance.

    Returns:
        InsightServiceSettings instance
    """
    return InsightServiceSettings()

