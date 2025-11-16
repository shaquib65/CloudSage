"""FastAPI application for CloudSage Metrics Service."""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api.routes_anomalies import router as anomalies_router
from .api.routes_metrics import router as metrics_router
from .core.config import get_settings
from .kafka.consumer import start_consumer, stop_consumer
from .services.ingestor import MetricsIngestor
from shared.db.bootstrap import init_db_schema
from shared.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Global ingestor instance
ingestor: MetricsIngestor | None = None
ingestor_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.

    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("Starting Metrics Service...")

    # Initialize database schema
    await init_db_schema()
    logger.info("DB schema ensured for Metrics Service")

    # Initialize Kafka consumer
    try:
        await start_consumer()
        logger.info("Kafka consumer started")
    except Exception as e:
        logger.error(f"Failed to start Kafka consumer: {e}")
        raise

    # Initialize and start ingestor in background
    global ingestor, ingestor_task
    ingestor = MetricsIngestor()
    ingestor_task = asyncio.create_task(ingestor.run())
    logger.info("Metrics ingestor started in background")

    logger.info("Metrics Service started successfully")

    yield

    # Shutdown
    logger.info("Shutting down Metrics Service...")

    # Cancel ingestor task
    if ingestor_task:
        try:
            ingestor_task.cancel()
            try:
                await ingestor_task
            except asyncio.CancelledError:
                pass
            logger.info("Metrics ingestor task cancelled")
        except Exception as e:
            logger.error(f"Error cancelling ingestor task: {e}")

    # Stop Kafka consumer
    try:
        await stop_consumer()
        logger.info("Kafka consumer stopped")
    except Exception as e:
        logger.error(f"Error stopping Kafka consumer: {e}")

    logger.info("Metrics Service shut down complete")


app = FastAPI(
    title="CloudSage Metrics Service",
    version="0.1.0",
    description="Service for ingesting and querying API metrics",
    lifespan=lifespan,
)

# Include routers
app.include_router(metrics_router)
app.include_router(anomalies_router)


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

