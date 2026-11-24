import time


class MonotonicClock:
    def read_seconds(self) -> float:
        """Return the monotonic time of this machine in seconds."""
        return time.monotonic()
