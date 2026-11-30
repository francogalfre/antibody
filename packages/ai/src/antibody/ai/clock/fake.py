class FakeClock:
    def __init__(self, start_in_seconds: float = 0.0) -> None:
        self.current_in_seconds = start_in_seconds

    def read_seconds(self) -> float:
        """Return the time the fake clock was set to."""
        return self.current_in_seconds

    def advance(self, seconds: float) -> None:
        """Move the fake clock forward."""
        self.current_in_seconds += seconds
