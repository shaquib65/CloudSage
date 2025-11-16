"""Anomaly detection service using rolling statistics and z-score analysis."""

import math
from collections import deque
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Any
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from shared.db.session import get_async_session
from shared.models.events import AnomalyEvent, ProbeMetricEvent, Severity
from shared.utils.time import utc_now

from ..core.config import AnomalyServiceSettings
from ..kafka.producer import send_anomaly
from ..models.anomaly_record import AnomalyRecord
from shared.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class RollingStats:
    """Rolling statistics using Welford's online algorithm."""

    count: int = 0
    mean: float = 0.0
    m2: float = 0.0  # Sum of squared differences from mean
    recent_values: deque[float] = field(default_factory=lambda: deque(maxlen=100))

    def update(self, value: float) -> None:
        """
        Update statistics with a new value using Welford's algorithm.

        Args:
            value: New value to add
        """
        self.count += 1
        delta = value - self.mean
        self.mean += delta / self.count
        delta2 = value - self.mean
        self.m2 += delta * delta2
        self.recent_values.append(value)

    @property
    def variance(self) -> float:
        """Calculate variance."""
        if self.count < 2:
            return 0.0
        return self.m2 / (self.count - 1)

    @property
    def stddev(self) -> float:
        """Calculate standard deviation."""
        return math.sqrt(self.variance)

    def z_score(self, value: float) -> float:
        """
        Calculate z-score for a value.

        Args:
            value: Value to calculate z-score for

        Returns:
            Z-score (0.0 if stddev is 0)
        """
        if self.stddev == 0:
            return 0.0
        return (value - self.mean) / self.stddev


class AnomalyDetector:
    """Service for detecting anomalies in probe metrics."""

    def __init__(self, settings: AnomalyServiceSettings):
        """
        Initialize the anomaly detector.

        Args:
            settings: Service settings
        """
        self.settings = settings
        # Key: (service_name, endpoint, environment, metric_type)
        # Value: RollingStats
        self.stats: dict[tuple[str, str, str, str], RollingStats] = {}

    def _get_severity(self, z_score: float) -> Severity:
        """
        Determine severity based on z-score.

        Args:
            z_score: Z-score value

        Returns:
            Severity level
        """
        if z_score >= 5.0:
            return Severity.CRITICAL
        elif z_score >= 4.0:
            return Severity.HIGH
        elif z_score >= 3.0:
            return Severity.MEDIUM
        else:
            return Severity.LOW

    async def _persist_anomaly(
        self, anomaly_event: AnomalyEvent, session: AsyncSession
    ) -> None:
        """
        Persist an anomaly to the database.

        Args:
            anomaly_event: AnomalyEvent to persist
            session: Database session
        """
        anomaly_record = AnomalyRecord(
            id=anomaly_event.anomaly_id,
            detected_at_utc=anomaly_event.detected_at_utc,
            window_start_utc=anomaly_event.window_start_utc,
            window_end_utc=anomaly_event.window_end_utc,
            service_name=anomaly_event.service_name,
            endpoint=anomaly_event.endpoint,
            environment=anomaly_event.environment,
            metric_type=anomaly_event.metric_type,
            observed_value=anomaly_event.observed_value,
            expected_value=anomaly_event.expected_value,
            units=anomaly_event.units,
            anomaly_score=anomaly_event.anomaly_score,
            severity=anomaly_event.severity.value,
            algorithm=anomaly_event.algorithm,
            supporting_stats=anomaly_event.supporting_stats,
            tags=anomaly_event.tags,
        )

        session.add(anomaly_record)
        await session.commit()

    async def _detect_latency_anomaly(
        self, event: ProbeMetricEvent, stats: RollingStats
    ) -> AnomalyEvent | None:
        """
        Detect latency anomaly for a probe metric event.

        Args:
            event: ProbeMetricEvent to analyze
            stats: Rolling statistics for this metric

        Returns:
            AnomalyEvent if anomaly detected, None otherwise
        """
        if stats.count < self.settings.min_sample_size:
            return None

        z_score = stats.z_score(float(event.latency_ms))

        if z_score < self.settings.latency_zscore_threshold:
            return None

        severity = self._get_severity(z_score)

        anomaly_id = uuid4()
        detected_at = utc_now()

        # Create AnomalyEvent
        # Calculate window_start_utc from the oldest value in recent_values if available
        window_start = detected_at
        if stats.recent_values and len(stats.recent_values) > 0:
            # Approximate window start as 30 seconds per sample (probe interval)
            window_start = detected_at - timedelta(seconds=stats.count * 30)
        
        anomaly_event = AnomalyEvent(
            anomaly_id=anomaly_id,
            detected_at_utc=detected_at,
            window_start_utc=window_start,
            window_end_utc=detected_at,
            service_name=event.service_name,
            endpoint=event.endpoint,
            environment=event.environment,
            metric_type="latency",
            observed_value=float(event.latency_ms),
            expected_value=stats.mean,
            units="ms",
            anomaly_score=z_score,
            severity=severity,
            algorithm="moving_zscore",
            supporting_stats={
                "mean": stats.mean,
                "std_dev": stats.stddev,
                "sample_size": stats.count,
                "variance": stats.variance,
            },
            tags=event.tags.copy() if event.tags else {},
        )

        return anomaly_event

    async def process_probe_metric(self, event: ProbeMetricEvent) -> None:
        """
        Process a probe metric event and detect anomalies.

        Args:
            event: ProbeMetricEvent to process
        """
        logger.debug(f"Processing probe metric: {event.service_name} {event.endpoint} latency={event.latency_ms}ms")
        try:
            # Key for latency metrics
            latency_key = (
                event.service_name,
                event.endpoint,
                event.environment,
                "latency",
            )

            # Get or create stats for latency
            if latency_key not in self.stats:
                self.stats[latency_key] = RollingStats()

            latency_stats = self.stats[latency_key]

            # Update rolling stats
            latency_stats.update(float(event.latency_ms))

            # Detect latency anomaly
            anomaly_event = await self._detect_latency_anomaly(event, latency_stats)

            if anomaly_event:
                logger.info(
                    f"Anomaly detected: {event.service_name} {event.endpoint} "
                    f"latency={event.latency_ms}ms, z-score={anomaly_event.anomaly_score:.2f}, "
                    f"severity={anomaly_event.severity.value}"
                )

                # Persist to database
                async for session in get_async_session():
                    try:
                        await self._persist_anomaly(anomaly_event, session)
                        logger.debug(f"Persisted anomaly {anomaly_event.anomaly_id} to database")
                    except Exception as e:
                        logger.error(f"Error persisting anomaly to database: {e}", exc_info=True)
                        await session.rollback()
                    break

                # Send to Kafka
                try:
                    await send_anomaly(anomaly_event)
                    logger.debug(f"Sent anomaly {anomaly_event.anomaly_id} to Kafka")
                except Exception as e:
                    logger.error(f"Error sending anomaly to Kafka: {e}", exc_info=True)

        except Exception as e:
            logger.error(f"Error processing probe metric: {e}", exc_info=True)
            # Don't re-raise - continue processing other events

