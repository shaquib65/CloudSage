"""Kafka producer for sending probe metrics."""

from aiokafka import AIOKafkaProducer

from shared.models.events import ProbeMetricEvent
from shared.kafka.client import create_kafka_producer

from ..core.config import get_settings
from shared.utils.logging import get_logger

logger = get_logger(__name__)

_producer: AIOKafkaProducer | None = None


async def start_producer() -> None:
    """
    Initialize and start the Kafka producer.

    Raises:
        Exception: If producer initialization fails
    """
    global _producer

    if _producer is not None:
        logger.warning("Producer already started")
        return

    settings = get_settings()
    _producer = await create_kafka_producer(
        bootstrap_servers=settings.kafka_bootstrap_servers
    )
    await _producer.start()
    logger.info(f"Started Kafka producer for topic: {settings.probe_metrics_topic}")


async def stop_producer() -> None:
    """Stop and close the Kafka producer."""
    global _producer

    if _producer is None:
        return

    try:
        await _producer.stop()
        logger.info("Stopped Kafka producer")
    except Exception as e:
        logger.error(f"Error stopping producer: {e}")
    finally:
        _producer = None


async def send_probe_metric(event: ProbeMetricEvent) -> None:
    """
    Send a probe metric event to Kafka.

    Args:
        event: ProbeMetricEvent to send

    Raises:
        RuntimeError: If producer is not started
        Exception: If sending fails
    """
    if _producer is None:
        raise RuntimeError("Kafka producer is not started. Call start_producer() first.")

    settings = get_settings()

    try:
        # Serialize the event (create_kafka_producer already handles Pydantic models)
        await _producer.send(settings.probe_metrics_topic, value=event)
        logger.debug(
            f"Sent probe metric event {event.event_id} to topic {settings.probe_metrics_topic}"
        )
    except Exception as e:
        logger.error(f"Failed to send probe metric event to Kafka: {e}")
        raise

