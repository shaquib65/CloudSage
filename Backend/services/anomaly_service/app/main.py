"""FastAPI application for CloudSage Anomaly Service."""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api.routes_anomalies import router as anomalies_router
from .core.config import get_settings
from .kafka.consumer import consume_forever, start_consumer, stop_consumer
from .kafka.producer import start_producer, stop_producer
from .services.detector import AnomalyDetector
from shared.db.bootstrap import init_db_schema
from shared.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Global detector instance
detector: AnomalyDetector | None = None
consumer_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.

    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("Starting Anomaly Service...")

    # Initialize database schema
    await init_db_schema()
    logger.info("DB schema ensured for Anomaly Service")

    # Initialize Kafka consumer
    try:
        await start_consumer()
        logger.info("Kafka consumer started")
    except Exception as e:
        logger.error(f"Failed to start Kafka consumer: {e}")
        raise

    # Initialize Kafka producer
    try:
        await start_producer()
        logger.info("Kafka producer started")
    except Exception as e:
        logger.error(f"Failed to start Kafka producer: {e}")
        # Try to stop consumer if producer fails
        await stop_consumer()
        raise

    # Initialize detector
    global detector, consumer_task
    detector = AnomalyDetector(settings)

    # Start background task to consume and process metrics
    async def run_consumer():
        try:
            await consume_forever(process_fn=detector.process_probe_metric)
        except Exception as e:
            logger.error(f"Error in consumer task: {e}", exc_info=True)
            raise
    
    consumer_task = asyncio.create_task(run_consumer())
    logger.info("Anomaly detector started in background")

    logger.info("Anomaly Service started successfully")

    yield

    # Shutdown
    logger.info("Shutting down Anomaly Service...")

    # Cancel consumer task
    if consumer_task:
        try:
            consumer_task.cancel()
            try:
                await consumer_task
            except asyncio.CancelledError:
                pass
            logger.info("Consumer task cancelled")
        except Exception as e:
            logger.error(f"Error cancelling consumer task: {e}")

    # Stop Kafka consumer
    try:
        await stop_consumer()
        logger.info("Kafka consumer stopped")
    except Exception as e:
        logger.error(f"Error stopping Kafka consumer: {e}")

    # Stop Kafka producer
    try:
        await stop_producer()
        logger.info("Kafka producer stopped")
    except Exception as e:
        logger.error(f"Error stopping Kafka producer: {e}")

    logger.info("Anomaly Service shut down complete")


app = FastAPI(
    title="CloudSage Anomaly Service",
    version="0.1.0",
    description="Service for detecting anomalies in API metrics",
    lifespan=lifespan,
)

# Include router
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

