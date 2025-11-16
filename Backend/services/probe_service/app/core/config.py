"""Service configuration using pydantic-settings."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class ProbeServiceSettings(BaseSettings):
    """Application settings loaded from environment variables."""

    cloudsage_env: str = "local"
    service_name: str = "probe-service"
    config_service_base_url: str
    kafka_bootstrap_servers: str
    probe_metrics_topic: str = "probe.metrics.raw"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache()
def get_settings() -> ProbeServiceSettings:
    """
    Get cached settings instance.

    Returns:
        ProbeServiceSettings instance
    """
    return ProbeServiceSettings()

