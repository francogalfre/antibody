from dataclasses import dataclass
from typing import Protocol


class Clock(Protocol):
    def read_seconds(self) -> float:
        """Return a steadily increasing time in seconds."""
        ...


@dataclass(frozen=True)
class RunDeadline:
    clock: Clock
    expires_at_in_seconds: float
