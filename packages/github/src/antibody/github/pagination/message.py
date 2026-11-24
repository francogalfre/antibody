from datetime import UTC, datetime

POINTS_EXHAUSTED_MESSAGE = (
    "The GitHub GraphQL points budget is exhausted. It is separate from the REST request "
    "limit that the X-RateLimit headers show. It resets at {reset_at} UTC."
)
POINTS_TOO_LOW_MESSAGE = (
    "The GitHub GraphQL points budget has {remaining} points left and a capped scan needs "
    "about {required}. It resets at {reset_at} UTC."
)
RESET_TIME_FORMAT = "%Y-%m-%d %H:%M"


def format_reset_time(reset_at: datetime) -> str:
    """Write a reset moment in UTC.

    Args:
        reset_at: When the budget resets.

    Returns:
        The moment as `YYYY-MM-DD HH:MM` in UTC.
    """
    return reset_at.astimezone(UTC).strftime(RESET_TIME_FORMAT)


def describe_points_exhaustion(reset_at: datetime) -> str:
    """Say that the GraphQL points budget ran out and when it comes back.

    Args:
        reset_at: When the budget resets.

    Returns:
        A message that names the GraphQL points budget and the reset time in UTC.
    """
    return POINTS_EXHAUSTED_MESSAGE.format(reset_at=format_reset_time(reset_at))


def describe_points_shortage(remaining: int, required: int, reset_at: datetime) -> str:
    """Say that the GraphQL points budget cannot cover a scan.

    Args:
        remaining: Points left.
        required: Points the scan is expected to cost.
        reset_at: When the budget resets.

    Returns:
        A message with both numbers and the reset time in UTC.
    """
    return POINTS_TOO_LOW_MESSAGE.format(
        remaining=remaining, required=required, reset_at=format_reset_time(reset_at)
    )
