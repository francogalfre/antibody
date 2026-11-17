import asyncio
from datetime import UTC, datetime


class SystemClock:
    def now(self) -> datetime:
        """Return the current time in UTC.

        Returns:
            A timezone-aware datetime.
        """
        return datetime.now(UTC)


class AsyncioSleeper:
    async def sleep(self, duration_in_seconds: float) -> None:
        """Suspend the current task.

        Args:
            duration_in_seconds: How long to wait.
        """
        await asyncio.sleep(duration_in_seconds)
