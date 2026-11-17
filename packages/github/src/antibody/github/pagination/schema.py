from datetime import datetime
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field

from antibody.github.pagination.limits import (
    RETRY_BASE_WAIT_IN_SECONDS,
    RETRY_MAXIMUM_ATTEMPTS,
    RETRY_MAXIMUM_WAIT_IN_SECONDS,
)


class RateLimit(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True)

    remaining: int
    cost: int
    reset_at: datetime = Field(alias="resetAt")


class RetryPolicy(BaseModel):
    model_config = ConfigDict(frozen=True)

    maximum_attempts: int = RETRY_MAXIMUM_ATTEMPTS
    base_wait_in_seconds: float = RETRY_BASE_WAIT_IN_SECONDS
    maximum_wait_in_seconds: float = RETRY_MAXIMUM_WAIT_IN_SECONDS


class Sleeper(Protocol):
    async def sleep(self, duration_in_seconds: float) -> None:
        """Suspend the current task for a duration."""
        ...


class Clock(Protocol):
    def now(self) -> datetime:
        """Return the current time."""
        ...
