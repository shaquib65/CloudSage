"""FastAPI application for CloudSage Config Service."""

from fastapi import FastAPI

from .api.routes_alert_rules import router as alert_rules_router
from .api.routes_apis import router as apis_router
from .core.config import get_settings
from shared.db.bootstrap import init_db_schema
from shared.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

app = FastAPI(
    title="CloudSage Config Service",
    version="0.1.0",
    description="Service for managing monitored APIs and alert rules",
)


@app.on_event("startup")
async def startup_event():
    """Initialize database schema on startup."""
    logger.info("Starting Config Service...")
    await init_db_schema()
    logger.info("DB schema ensured for Config Service")


# Include routers
app.include_router(apis_router)
app.include_router(alert_rules_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Health status information
    """
    return {
        "status": "ok",
        "service": settings.service_name,
    }

