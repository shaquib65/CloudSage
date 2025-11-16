"""Kafka consumer for consuming probe metrics."""

from collections.abc import Awaitable, Callable

from aiokafka import AIOKafkaConsumer

from shared.models.events import ProbeMetricEvent
from shared.kafka.client import create_kafka_consumer

from ..core.config import get_settings
from shared.utils.logging import get_logger

logger = get_logger(__name__)

_consumer: AIOKafkaConsumer | None = None


async def start_consumer() -> None:
    """
    Initialize and start the Kafka consumer.

    Raises:
        Exception: If consumer initialization fails
    """
    global _consumer

    if _consumer is not None:
        logger.warning("Consumer already started")
        return

    settings = get_settings()
    _consumer = await create_kafka_consumer(
        topics=[settings.probe_metrics_topic],
        group_id=settings.kafka_consumer_group_id,
        bootstrap_servers=settings.kafka_bootstrap_servers,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
    )
    await _consumer.start()
    logger.info(
        f"Started Kafka consumer for topic {settings.probe_metrics_topic} "
        f"with group_id {settings.kafka_consumer_group_id}"
    )


async def stop_consumer() -> None:
    """Stop and close the Kafka consumer."""
    global _consumer

    if _consumer is None:
        return

    try:
        await _consumer.stop()
        logger.info("Stopped Kafka consumer")
    except Exception as e:
        logger.error(f"Error stopping consumer: {e}")
    finally:
        _consumer = None


async def consume_forever(
    process_fn: Callable[[ProbeMetricEvent], Awaitable[None]],
) -> None:
    """
    Consume messages from Kafka forever and process them.

    Args:
        process_fn: Async function to process each ProbeMetricEvent

    Raises:
        RuntimeError: If consumer is not started
    """
    if _consumer is None:
        raise RuntimeError("Kafka consumer is not started. Call start_consumer() first.")

    logger.info("Starting to consume messages from Kafka...")
    logger.info("Entering message consumption loop...")
    logger.info(f"Consumer object: {_consumer}, type: {type(_consumer)}")
    
    message_count = 0
    logger.info("About to start async for loop...")
    
    try:
        async for message in _consumer:
            message_count += 1
            logger.info(f"Got message #{message_count} from async iterator!")
            try:
                logger.info(f"Received message from Kafka: topic={message.topic}, partition={message.partition}, offset={message.offset}")
                # The consumer's value_deserializer should already handle JSON parsing
                # and the create_kafka_consumer helper should return a dict
                if isinstance(message.value, dict):
                    logger.debug(f"Message value type: dict, keys: {list(message.value.keys())}")
                    # Parse into ProbeMetricEvent
                    event = ProbeMetricEvent.model_validate(message.value)
                    logger.info(f"Parsed ProbeMetricEvent: {event.service_name} {event.endpoint} latency={event.latency_ms}ms")
                    await process_fn(event)
                    logger.debug(f"Successfully processed message for {event.service_name}")
                else:
                    logger.warning(f"Unexpected message value type: {type(message.value)}, value: {message.value}")
            except Exception as e:
                logger.error(f"Error processing message: {e}", exc_info=True)
                # Continue processing other messages even if one fails
    except Exception as e:
        logger.error(f"Error in consume_forever loop: {e}", exc_info=True)
        raise

