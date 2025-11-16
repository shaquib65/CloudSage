"""Alert service for sending Slack and email notifications for anomalous metrics."""

import os
import smtplib
from email.message import EmailMessage
from typing import Any

import httpx

from ..models.api_metric import ApiMetric
from shared.utils.logging import get_logger

logger = get_logger(__name__)


def is_metric_anomalous(metric: ApiMetric) -> bool:
    """
    Determine if a metric is anomalous.

    A metric is anomalous if:
    - success is False
    OR
    - tags contains a non-null "error" key

    Args:
        metric: ApiMetric to check

    Returns:
        True if metric is anomalous, False otherwise
    """
    if not metric.success:
        return True

    if metric.tags and "error" in metric.tags and metric.tags.get("error") is not None:
        return True

    return False


async def send_slack_alert_if_anomalous(metric: ApiMetric, logger_instance: Any) -> None:
    """
    Send a Slack alert if the metric is anomalous.

    Args:
        metric: ApiMetric to check and potentially alert on
        logger_instance: Logger instance for logging
    """
    if not is_metric_anomalous(metric):
        return

    slack_webhook_url = os.getenv("SLACK_WEBHOOK_URL")

    if not slack_webhook_url:
        logger_instance.warning("SLACK_WEBHOOK_URL not configured, skipping Slack alert")
        return

    # Build human-readable message
    tags_str = ""
    if metric.tags:
        tag_parts = []
        if "category" in metric.tags:
            tag_parts.append(f"category={metric.tags['category']}")
        if "error" in metric.tags:
            tag_parts.append(f"error={metric.tags['error']}")
        if tag_parts:
            tags_str = f" | Tags: {', '.join(tag_parts)}"

    message = (
        f"🚨 CloudSage Anomaly Alert\n\n"
        f"Service: {metric.service_name}\n"
        f"Endpoint: {metric.endpoint}\n"
        f"Environment: {metric.environment}\n"
        f"Status Code: {metric.status_code}\n"
        f"Success: {metric.success}\n"
        f"Latency: {metric.latency_ms}ms\n"
        f"Timestamp: {metric.timestamp_utc.isoformat()}{tags_str}"
    )

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                slack_webhook_url,
                json={"text": message},
            )
            response.raise_for_status()
            logger_instance.info(f"Slack alert sent for metric {metric.id}")
    except Exception as e:
        logger_instance.error(f"Failed to send Slack alert: {e}", exc_info=True)
        # Don't raise - alerts must not break ingestion


async def send_email_alert_if_anomalous(metric: ApiMetric, logger_instance: Any) -> None:
    """
    Send an email alert if the metric is anomalous.

    Args:
        metric: ApiMetric to check and potentially alert on
        logger_instance: Logger instance for logging
    """
    if not is_metric_anomalous(metric):
        return

    # Read configuration from environment
    email_enabled = os.getenv("ALERT_EMAIL_ENABLED", "true").lower()
    if email_enabled == "false":
        return

    email_from = os.getenv("ALERT_EMAIL_FROM", "cloudsage-alerts@example.com")
    email_to = os.getenv("ALERT_EMAIL_TO", "test-recipient@example.com")
    smtp_host = os.getenv("ALERT_EMAIL_SMTP_HOST", "mailhog")
    smtp_port = int(os.getenv("ALERT_EMAIL_SMTP_PORT", "1025"))

    # Build email body
    tags_info = ""
    if metric.tags:
        tag_parts = []
        if "category" in metric.tags:
            tag_parts.append(f"Category: {metric.tags['category']}")
        if "error" in metric.tags:
            tag_parts.append(f"Error: {metric.tags['error']}")
        if tag_parts:
            tags_info = "\n" + "\n".join(tag_parts)

    body = (
        f"Anomaly detected in CloudSage monitoring:\n\n"
        f"Service: {metric.service_name}\n"
        f"Endpoint: {metric.endpoint}\n"
        f"Environment: {metric.environment}\n"
        f"Status Code: {metric.status_code}\n"
        f"Success: {metric.success}\n"
        f"Latency: {metric.latency_ms}ms\n"
        f"Timestamp: {metric.timestamp_utc.isoformat()}{tags_info}"
    )

    subject = f"[CloudSage] Anomaly detected: {metric.service_name} ({metric.environment})"

    try:
        # Create email message
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = email_from
        msg["To"] = email_to
        msg.set_content(body)

        # Send via SMTP (no TLS, no auth for Mailhog)
        with smtplib.SMTP(smtp_host, smtp_port) as smtp:
            smtp.send_message(msg)

        logger_instance.info(f"Email alert sent for metric {metric.id} to {email_to}")
    except Exception as e:
        logger_instance.error(f"Failed to send email alert: {e}", exc_info=True)
        # Don't raise - alerts must not break ingestion

