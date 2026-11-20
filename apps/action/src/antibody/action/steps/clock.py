from datetime import UTC, datetime


def read_current_time() -> datetime:
    """Read the current time in UTC."""
    return datetime.now(UTC)
