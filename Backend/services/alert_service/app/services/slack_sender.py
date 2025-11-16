"""Slack notification sender."""

import httpx

from ..core.config import get_settings
from shared.utils.logging import get_logger

logger = get_logger(__name__)


async def send_slack_alert(title: str, message: str) -> bool:
    """
    Send a Slack alert via webhook.

    Args:
        title: Alert title
        message: Alert message

    Returns:
        True if sent successfully, False otherwise
    """
    settings = get_settings()

    if not settings.slack_webhook_url:
        logger.warning("SLACK_WEBHOOK_URL not configured, skipping Slack notification")
        return False

    try:
        payload = {"text": f"{title}\n{message}"}

        async with httpx.AsyncClient() as client:
            response = await client.post(
                settings.slack_webhook_url,
                json=payload,
                timeout=10.0,
            )

            if 200 <= response.status_code < 300:
                logger.info(f"Slack alert sent successfully: {title}")
                return True
            else:
                logger.error(
                    f"Failed to send Slack alert: status_code={response.status_code}, "
                    f"response={response.text}"
                )
                return False

    except Exception as e:
        logger.error(f"Error sending Slack alert: {e}", exc_info=True)
        return False

