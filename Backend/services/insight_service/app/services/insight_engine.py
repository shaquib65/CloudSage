"""Insight engine for processing anomalies and generating insights."""

from typing import Any
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from shared.db.session import get_async_session
from shared.models.events import AnomalyEvent, InsightRecord as InsightRecordEvent
from shared.utils.time import utc_now

from ..clients.llm_client import generate_insight
from ..core.config import InsightServiceSettings
from ..kafka.producer import send_insight
from ..models.insight_record import InsightRecord
from shared.utils.logging import get_logger

logger = get_logger(__name__)


class InsightEngine:
    """Engine for processing anomalies and generating insights."""

    def __init__(self, settings: InsightServiceSettings):
        """
        Initialize the insight engine.

        Args:
            settings: Service settings
        """
        self.settings = settings

    def _build_context(self, anomaly: AnomalyEvent) -> dict[str, Any]:
        """
        Build a context dictionary from an anomaly event.

        Args:
            anomaly: AnomalyEvent to build context from

        Returns:
            Context dictionary
        """
        return {
            "metric_type": anomaly.metric_type,
            "observed_value": anomaly.observed_value,
            "expected_value": anomaly.expected_value,
            "units": anomaly.units,
            "severity": anomaly.severity.value,
            "anomaly_score": anomaly.anomaly_score,
            "algorithm": anomaly.algorithm,
            "service_name": anomaly.service_name,
            "endpoint": anomaly.endpoint,
            "environment": anomaly.environment,
            "supporting_stats": anomaly.supporting_stats,
            "tags": anomaly.tags,
        }

    async def process_anomaly(self, anomaly: AnomalyEvent) -> None:
        """
        Process an anomaly and generate an insight.

        Args:
            anomaly: AnomalyEvent to process
        """
        try:
            # Build context from anomaly
            context = self._build_context(anomaly)

            # Generate insight using LLM
            insight_data = await generate_insight(anomaly, context=context)

            # Create ORM InsightRecord
            insight_id = uuid4()
            generated_at = utc_now()

            insight_record = InsightRecord(
                id=insight_id,
                anomaly_id=anomaly.anomaly_id,
                generated_at_utc=generated_at,
                summary=insight_data["summary"],
                root_cause_hypothesis=insight_data["root_cause_hypothesis"],
                recommended_actions=insight_data["recommended_actions"],
                llm_model=insight_data["llm_model"],
                prompt_version=insight_data["prompt_version"],
                raw_context=insight_data.get("raw_context"),
            )

            # Persist to database
            async for session in get_async_session():
                try:
                    session.add(insight_record)
                    await session.commit()
                    logger.info(
                        f"Persisted insight {insight_id} for anomaly {anomaly.anomaly_id}"
                    )
                except Exception as e:
                    logger.error(f"Error persisting insight to database: {e}", exc_info=True)
                    await session.rollback()
                break

            # Create Pydantic InsightRecord event
            insight_event = InsightRecordEvent(
                insight_id=insight_id,
                anomaly_id=anomaly.anomaly_id,
                generated_at_utc=generated_at,
                summary=insight_data["summary"],
                root_cause_hypothesis=insight_data["root_cause_hypothesis"],
                recommended_actions=insight_data["recommended_actions"],
                llm_model=insight_data["llm_model"],
                prompt_version=insight_data["prompt_version"],
                raw_context=insight_data.get("raw_context"),
            )

            # Emit to Kafka (if producer is active)
            try:
                await send_insight(insight_event)
                logger.debug(f"Sent insight event {insight_id} to Kafka")
            except Exception as e:
                logger.error(f"Error sending insight to Kafka: {e}", exc_info=True)
                # Don't fail the whole process if Kafka fails

        except Exception as e:
            logger.error(f"Error processing anomaly: {e}", exc_info=True)
            # Don't re-raise - continue processing other anomalies

