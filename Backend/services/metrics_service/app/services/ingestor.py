"""Metrics ingestor service for consuming Kafka events and persisting to DB."""

from shared.db.session import get_async_session
from shared.models.events import ProbeMetricEvent

from ..kafka.consumer import consume_forever
from ..models.api_metric import ApiMetric
from .alerts import send_email_alert_if_anomalous, send_slack_alert_if_anomalous
from shared.utils.logging import get_logger

logger = get_logger(__name__)


class MetricsIngestor:
    """Service for ingesting probe metrics from Kafka into the database."""

    async def handle_probe_metric(self, event: ProbeMetricEvent) -> None:
        """
        Handle a single probe metric event by persisting it to the database.

        Args:
            event: ProbeMetricEvent to persist
        """
        async for session in get_async_session():
            try:
                # Create ApiMetric from ProbeMetricEvent
                api_metric = ApiMetric(
                    timestamp_utc=event.timestamp_utc,
                    service_name=event.service_name,
                    endpoint=event.endpoint,
                    environment=event.environment,
                    region=event.region,
                    status_code=event.status_code,
                    success=event.success,
                    latency_ms=event.latency_ms,
                    probe_id=event.probe_id,
                    tags=event.tags,
                )

                session.add(api_metric)
                await session.commit()

                logger.debug(
                    f"Persisted metric for {event.service_name} {event.endpoint}: "
                    f"status={event.status_code}, latency={event.latency_ms}ms"
                )

                # Send alerts if metric is anomalous (after successful DB commit)
                await send_slack_alert_if_anomalous(api_metric, logger)
                await send_email_alert_if_anomalous(api_metric, logger)
            except Exception as e:
                logger.error(f"Error persisting probe metric to database: {e}", exc_info=True)
                await session.rollback()
                # Don't re-raise - we want to continue processing other messages
            break  # Exit the async generator after one iteration

    async def run(self) -> None:
        """
        Run the ingestor: consume messages from Kafka and persist them.

        This method runs forever until the consumer is stopped.
        """
        logger.info("Starting metrics ingestor...")
        try:
            await consume_forever(process_fn=self.handle_probe_metric)
        except Exception as e:
            logger.error(f"Metrics ingestor stopped with error: {e}", exc_info=True)
            raise

