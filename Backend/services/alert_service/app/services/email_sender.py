"""Email notification sender (stub implementation)."""

from shared.utils.logging import get_logger

logger = get_logger(__name__)


async def send_email_alert(subject: str, body: str, recipients: list[str]) -> bool:
    """
    Send an email alert (stub implementation - just logs for now).

    Args:
        subject: Email subject
        body: Email body
        recipients: List of email recipients

    Returns:
        True (simulating success for now)
    """
    logger.info(
        f"Email alert would be sent:\n"
        f"  Subject: {subject}\n"
        f"  Recipients: {', '.join(recipients)}\n"
        f"  Body: {body[:100]}..." if len(body) > 100 else f"  Body: {body}"
    )
    # Stub: return True to simulate success
    # In the future, integrate with a real email provider (SendGrid, SES, etc.)
    return True

