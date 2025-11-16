"""FastAPI application for CloudSage Probe Service."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api.deps import set_prober
from .api.routes_probe import router as probe_router
from .core.config import get_settings
from .kafka.producer import start_producer, stop_producer
from .services.prober import Prober
from shared.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Global prober instance
prober: Prober | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.

    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("Starting Probe Service...")

    # Initialize Kafka producer
    try:
        await start_producer()
        logger.info("Kafka producer started")
    except Exception as e:
        logger.error(f"Failed to start Kafka producer: {e}")
        raise

    # Initialize Prober
    global prober
    prober = Prober()
    set_prober(prober)

    try:
        await prober.start()
        logger.info("Prober started")
    except Exception as e:
        logger.error(f"Failed to start prober: {e}")
        # Try to stop producer if prober fails
        await stop_producer()
        raise

    logger.info("Probe Service started successfully")

    yield

    # Shutdown
    logger.info("Shutting down Probe Service...")

    # Stop prober
    if prober:
        try:
            await prober.stop()
            logger.info("Prober stopped")
        except Exception as e:
            logger.error(f"Error stopping prober: {e}")

    # Stop Kafka producer
    try:
        await stop_producer()
        logger.info("Kafka producer stopped")
    except Exception as e:
        logger.error(f"Error stopping Kafka producer: {e}")

    logger.info("Probe Service shut down complete")


app = FastAPI(
    title="CloudSage Probe Service",
    version="0.1.0",
    description="Service for probing monitored APIs and emitting metrics",
    lifespan=lifespan,
)

# Include router
app.include_router(probe_router)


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

