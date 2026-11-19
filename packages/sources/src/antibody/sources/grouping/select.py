from antibody.contracts.group.schema import Group
from antibody.sources.grouping.rank import rank_groups_by_recurrence


def select_groups_for_engineer(
    groups: tuple[Group, ...], seen_fingerprints: frozenset[str], groups_per_run: int
) -> tuple[Group, ...]:
    """Pick the groups the engineer works on in this run.

    Args:
        groups: The recurring groups of the run.
        seen_fingerprints: Fingerprints already seen unchanged in state.
        groups_per_run: How many groups one run may take.

    Returns:
        The top groups by recurrence and recency that were not seen unchanged.
    """
    unseen = tuple(group for group in groups if group.fingerprint not in seen_fingerprints)

    return rank_groups_by_recurrence(unseen)[:groups_per_run]
