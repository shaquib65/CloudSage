"""Alert engine for processing anomalies and sending alerts."""

from datetime import datetime, timedelta
from typing import Any
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from shared.db.session import get_async_session
from shared.models.events import AlertEvent, AnomalyEvent, Severity
from shared.utils.time import utc_now

from ..clients.config_service_client import AlertRuleRemote, fetch_active_alert_rules
from ..kafka.producer import send_alert
from ..models.alert_record import AlertRecord
from ..services.email_sender import send_email_alert
from ..services.slack_sender import send_slack_alert
from ..core.config import AlertServiceSettings
from shared.utils.logging import get_logger

logger = get_logger(__name__)


class AlertEngine:
    """Engine for processing anomalies and generating alerts."""

    def __init__(self, settings: AlertServiceSettings):
        """
        Initialize the alert engine.

        Args:
            settings: Service settings
        """
        self.settings = settings
        self.loaded_rules: list[AlertRuleRemote] = []
        # Key: (rule_id, service_name, endpoint, metric_type, severity)
        # Value: datetime of last alert
        self.cooldown_cache: dict[tuple[str, str, str, str, str], datetime] = {}

    async def reload_rules(self) -> None:
        """Reload alert rules from config service."""
        try:
            self.loaded_rules = await fetch_active_alert_rules()
            logger.info(f"Reloaded {len(self.loaded_rules)} alert rules")
        except Exception as e:
            logger.error(f"Failed to reload alert rules: {e}", exc_info=True)

    def _severity_to_level(self, severity: str) -> int:
        """
        Convert severity string to numeric level for comparison.

        Args:
            severity: Severity string (low, medium, high, critical)

        Returns:
            Numeric level (0-3)
        """
        severity_map = {
            "low": 0,
            "medium": 1,
            "high": 2,
            "critical": 3,
        }
        return severity_map.get(severity.lower(), 0)

    def _match_rules(self, anomaly: AnomalyEvent) -> list[AlertRuleRemote]:
        """
        Find alert rules that match the anomaly.

        Args:
            anomaly: AnomalyEvent to match against

        Returns:
            List of matching alert rules
        """
        matching_rules = []

        for rule in self.loaded_rules:
            if not rule.is_active:
                continue

            if rule.metric_type != anomaly.metric_type:
                continue

            if rule.service_name is not None and rule.service_name != anomaly.service_name:
                continue

            if rule.endpoint is not None and rule.endpoint != anomaly.endpoint:
                continue

            # Check severity threshold
            anomaly_severity_level = self._severity_to_level(anomaly.severity.value)
            rule_severity_level = self._severity_to_level(rule.min_severity)

            if anomaly_severity_level < rule_severity_level:
                continue

            matching_rules.append(rule)

        return matching_rules

    def _is_in_cooldown(self, rule: AlertRuleRemote, anomaly: AnomalyEvent) -> bool:
        """
        Check if an alert is in cooldown period.

        Args:
            rule: Alert rule
            anomaly: Anomaly event

        Returns:
            True if in cooldown, False otherwise
        """
        key = (
            str(rule.id),
            anomaly.service_name,
            anomaly.endpoint,
            anomaly.metric_type,
            anomaly.severity.value,
        )

        if key not in self.cooldown_cache:
            return False

        last_alert_time = self.cooldown_cache[key]
        cooldown_end = last_alert_time + timedelta(seconds=rule.cooldown_seconds)
        now = utc_now()

        return now < cooldown_end

    def _update_cooldown(self, rule: AlertRuleRemote, anomaly: AnomalyEvent) -> None:
        """
        Update cooldown cache for a rule and anomaly.

        Args:
            rule: Alert rule
            anomaly: Anomaly event
        """
        key = (
            str(rule.id),
            anomaly.service_name,
            anomaly.endpoint,
            anomaly.metric_type,
            anomaly.severity.value,
        )
        self.cooldown_cache[key] = utc_now()

    async def process_anomaly(self, anomaly: AnomalyEvent, db_session: AsyncSession) -> None:
        """
        Process an anomaly and generate alerts if rules match.

        Args:
            anomaly: AnomalyEvent to process
            db_session: Database session
        """
        try:
            matching_rules = self._match_rules(anomaly)

            if not matching_rules:
                logger.debug(
                    f"No matching alert rules for anomaly {anomaly.anomaly_id} "
                    f"({anomaly.service_name} {anomaly.endpoint})"
                )
                return

            for rule in matching_rules:
                if self._is_in_cooldown(rule, anomaly):
                    logger.debug(
                        f"Alert for anomaly {anomaly.anomaly_id} is in cooldown "
                        f"(rule {rule.id})"
                    )
                    continue

                # Build alert title and message
                title = (
                    f"[CloudSage] {anomaly.metric_type} anomaly in {anomaly.service_name}"
                )
                short_message = (
                    f"Observed {anomaly.observed_value:.2f} {anomaly.units} "
                    f"(expected {anomaly.expected_value:.2f} {anomaly.units}), "
                    f"z-score: {anomaly.anomaly_score:.2f}, "
                    f"severity: {anomaly.severity.value}"
                )

                # Build AlertEvent
                alert_id = uuid4()
                created_at = utc_now()

                alert_event = AlertEvent(
                    alert_id=alert_id,
                    anomaly_id=anomaly.anomaly_id,
                    created_at_utc=created_at,
                    severity=anomaly.severity,
                    channel=rule.channels,
                    status="sent",  # Will be updated if sending fails
                    title=title,
                    short_message=short_message,
                    details_url=f"https://cloudsage.local/anomalies/{anomaly.anomaly_id}",
                    targets={"slack_channel": "#ops-alerts"},
                )

                # Send via channels
                slack_sent = False
                email_sent = False

                if "slack" in rule.channels:
                    slack_sent = await send_slack_alert(title, short_message)
                    if not slack_sent:
                        alert_event.status = "failed"

                if "email" in rule.channels:
                    email_sent = await send_email_alert(
                        subject=title,
                        body=short_message,
                        recipients=["ops@company.com"],  # Placeholder
                    )
                    if not email_sent:
                        alert_event.status = "failed"

                # Persist to database
                alert_record = AlertRecord(
                    id=alert_id,
                    anomaly_id=anomaly.anomaly_id,
                    created_at_utc=created_at,
                    severity=anomaly.severity.value,
                    channels=rule.channels,
                    status=alert_event.status,
                    title=title,
                    short_message=short_message,
                    details_url=alert_event.details_url,
                    targets=alert_event.targets,
                )

                db_session.add(alert_record)
                await db_session.commit()

                logger.info(
                    f"Alert {alert_id} created for anomaly {anomaly.anomaly_id} "
                    f"(slack={slack_sent}, email={email_sent})"
                )

                # Emit to Kafka
                try:
                    await send_alert(alert_event)
                    logger.debug(f"Sent alert event {alert_id} to Kafka")
                except Exception as e:
                    logger.error(f"Error sending alert to Kafka: {e}", exc_info=True)

                # Update cooldown
                self._update_cooldown(rule, anomaly)

        except Exception as e:
            logger.error(f"Error processing anomaly: {e}", exc_info=True)
            await db_session.rollback()
            # Don't re-raise - continue processing other anomalies

