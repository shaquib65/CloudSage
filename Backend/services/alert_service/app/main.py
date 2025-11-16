"""FastAPI application for CloudSage Alert Service."""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .api.routes_alerts import router as alerts_router
from .clients.config_service_client import close_config_service_client
from .core.config import get_settings
from .kafka.consumer import consume_forever, start_consumer, stop_consumer
from .kafka.producer import start_producer, stop_producer
from .services.alert_engine import AlertEngine
from shared.db.bootstrap import init_db_schema
from shared.db.session import get_async_session
from shared.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Global alert engine instance
alert_engine: AlertEngine | None = None
consumer_task: asyncio.Task | None = None


async def process_anomaly_with_db(anomaly_event):
    """
    Process an anomaly event with a database session.

    Args:
        anomaly_event: AnomalyEvent to process
    """
    async for db_session in get_async_session():
        try:
            await alert_engine.process_anomaly(anomaly_event, db_session)
        finally:
            break  # Exit the async generator after one iteration


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.

    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("Starting Alert Service...")

    # Initialize database schema
    await init_db_schema()
    logger.info("DB schema ensured for Alert Service")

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

    # Initialize alert engine
    global alert_engine, consumer_task
    alert_engine = AlertEngine(settings)

    # Load alert rules
    try:
        await alert_engine.reload_rules()
        logger.info("Alert rules loaded")
    except Exception as e:
        logger.warning(f"Failed to load alert rules on startup: {e}")
        # Continue anyway - rules can be reloaded later

    # Start background task to consume and process anomalies
    consumer_task = asyncio.create_task(
        consume_forever(process_fn=process_anomaly_with_db)
    )
    logger.info("Alert engine started in background")

    logger.info("Alert Service started successfully")

    yield

    # Shutdown
    logger.info("Shutting down Alert Service...")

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

    # Close config service client
    try:
        await close_config_service_client()
        logger.info("Config service client closed")
    except Exception as e:
        logger.error(f"Error closing config service client: {e}")

    logger.info("Alert Service shut down complete")


app = FastAPI(
    title="CloudSage Alert Service",
    version="0.1.0",
    description="Service for processing anomalies and sending alerts",
    lifespan=lifespan,
)

# Include router
app.include_router(alerts_router)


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

