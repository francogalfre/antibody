from datetime import datetime, timedelta

from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.state.schema import StateFile


def find_window_start(
    state: StateFile, configuration: AntibodyConfiguration, now: datetime
) -> datetime:
    """Start at the cursor, but never earlier than the lookback window."""
    lookback_start = now - timedelta(days=configuration.lookback_in_days)

    if state.cursor is None:
        return lookback_start

    return max(datetime.fromisoformat(state.cursor), lookback_start)
