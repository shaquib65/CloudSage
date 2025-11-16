"""Kafka producer and consumer helpers using aiokafka."""

import json
import os
from collections.abc import Callable
from typing import Any, Optional

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from pydantic import BaseModel

from ..utils.logging import get_logger

logger = get_logger(__name__)


def get_kafka_bootstrap_servers() -> str:
    """
    Get Kafka bootstrap servers from environment.

    Returns:
        Comma-separated string of Kafka broker addresses

    Raises:
        ValueError: If KAFKA_BOOTSTRAP_SERVERS is not set in environment.
    """
    servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS")
    if not servers:
        raise ValueError(
            "KAFKA_BOOTSTRAP_SERVERS environment variable is not set. "
            "Expected format: kafka:9092 or localhost:9092"
        )
    return servers


async def create_kafka_producer(
    bootstrap_servers: Optional[str] = None,
    value_serializer: Optional[Callable[[Any], bytes]] = None,
    key_serializer: Optional[Callable[[Any], bytes | None]] = None,
) -> AIOKafkaProducer:
    """
    Create an async Kafka producer.

    Args:
        bootstrap_servers: Kafka bootstrap servers (defaults to KAFKA_BOOTSTRAP_SERVERS env var)
        value_serializer: Function to serialize message values (defaults to JSON)
        key_serializer: Function to serialize message keys (defaults to JSON)

    Returns:
        Configured AIOKafkaProducer instance

    Example:
        ```python
        producer = await create_kafka_producer()
        await producer.start()
        await producer.send("metrics-topic", value={"key": "value"})
        await producer.stop()
        ```
    """
    servers = bootstrap_servers or get_kafka_bootstrap_servers()

    # Default serializers
    if value_serializer is None:

        def default_value_serializer(value: Any) -> bytes:
            if isinstance(value, BaseModel):
                return value.model_dump_json().encode("utf-8")
            if isinstance(value, (dict, list)):
                return json.dumps(value).encode("utf-8")
            if isinstance(value, str):
                return value.encode("utf-8")
            if isinstance(value, bytes):
                return value
            return str(value).encode("utf-8")

        value_serializer = default_value_serializer

    if key_serializer is None:

        def default_key_serializer(key: Any) -> bytes | None:
            if key is None:
                return None
            if isinstance(key, str):
                return key.encode("utf-8")
            if isinstance(key, bytes):
                return key
            return str(key).encode("utf-8")

        key_serializer = default_key_serializer

    producer = AIOKafkaProducer(
        bootstrap_servers=servers,
        value_serializer=value_serializer,
        key_serializer=key_serializer,
    )

    logger.info(f"Created Kafka producer for bootstrap servers: {servers}")
    return producer


async def create_kafka_consumer(
    topics: list[str],
    group_id: str,
    bootstrap_servers: Optional[str] = None,
    value_deserializer: Optional[Callable[[bytes], Any]] = None,
    key_deserializer: Optional[Callable[[bytes | None], str | None]] = None,
    auto_offset_reset: str = "latest",
    enable_auto_commit: bool = True,
) -> AIOKafkaConsumer:
    """
    Create an async Kafka consumer.

    Args:
        topics: List of topic names to subscribe to
        group_id: Consumer group ID
        bootstrap_servers: Kafka bootstrap servers (defaults to KAFKA_BOOTSTRAP_SERVERS env var)
        value_deserializer: Function to deserialize message values (defaults to JSON)
        key_deserializer: Function to deserialize message keys (defaults to JSON)
        auto_offset_reset: Where to start reading if no offset is stored ('earliest' or 'latest')
        enable_auto_commit: Whether to automatically commit offsets

    Returns:
        Configured AIOKafkaConsumer instance

    Example:
        ```python
        consumer = await create_kafka_consumer(
            topics=["metrics-topic"],
            group_id="metrics-service"
        )
        await consumer.start()
        async for msg in consumer:
            print(f"Received: {msg.value}")
        await consumer.stop()
        ```
    """
    servers = bootstrap_servers or get_kafka_bootstrap_servers()

    # Default deserializers
    if value_deserializer is None:

        def default_value_deserializer(value: bytes) -> Any:
            try:
                return json.loads(value.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                return value.decode("utf-8", errors="replace")

        value_deserializer = default_value_deserializer

    if key_deserializer is None:

        def default_key_deserializer(key: bytes | None) -> str | None:
            if key is None:
                return None
            return key.decode("utf-8")

        key_deserializer = default_key_deserializer

    consumer = AIOKafkaConsumer(
        *topics,
        bootstrap_servers=servers,
        group_id=group_id,
        value_deserializer=value_deserializer,
        key_deserializer=key_deserializer,
        auto_offset_reset=auto_offset_reset,
        enable_auto_commit=enable_auto_commit,
    )

    logger.info(
        f"Created Kafka consumer for topics {topics} with group_id={group_id} "
        f"on bootstrap servers: {servers}"
    )
    return consumer

