"""Time utility functions for CloudSage services."""

from datetime import datetime, timezone


def utc_now() -> datetime:
    """
    Get the current UTC datetime with timezone awareness.

    Returns:
        Timezone-aware datetime object in UTC

    Example:
        ```python
        from shared.utils.time import utc_now

        now = utc_now()
        print(now)  # 2024-01-15 10:30:00+00:00
        ```
    """
    return datetime.now(timezone.utc)

