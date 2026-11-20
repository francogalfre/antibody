from datetime import datetime

from antibody.contracts.state.schema import TrackedRule


def find_effective_moment(rule: TrackedRule) -> datetime:
    """Return the moment a tracked rule started to act on the repository.

    Args:
        rule: A tracked rule.

    Returns:
        The merge date when known, otherwise the moment the rule was proposed.
    """
    if rule.merged_at is not None:
        return rule.merged_at

    return rule.created_at
