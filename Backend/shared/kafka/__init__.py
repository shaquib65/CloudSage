"""Kafka client utilities for CloudSage backend services."""

from .client import create_kafka_consumer, create_kafka_producer

__all__ = [
    "create_kafka_producer",
    "create_kafka_consumer",
]

