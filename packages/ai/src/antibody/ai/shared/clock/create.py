from antibody.ai.shared.clock.limits import SECONDS_PER_MINUTE
from antibody.ai.shared.clock.schema import Clock, RunDeadline


def create_run_deadline(clock: Clock, maximum_run_minutes: float) -> RunDeadline:
    """Start the wall-clock limit of a run now.

    Args:
        clock: The clock that measures the run.
        maximum_run_minutes: How long the run may last.

    Returns:
        The deadline, counted from this moment.
    """
    return RunDeadline(
        clock=clock,
        expires_at_in_seconds=clock.read_seconds() + maximum_run_minutes * SECONDS_PER_MINUTE,
    )


def has_time_expired(deadline: RunDeadline) -> bool:
    """Tell whether the wall-clock limit of the run has passed.

    Args:
        deadline: The deadline of the run.

    Returns:
        True when the clock has reached the deadline.
    """
    return deadline.clock.read_seconds() >= deadline.expires_at_in_seconds
