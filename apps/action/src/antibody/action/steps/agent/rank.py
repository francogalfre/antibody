from antibody.action.steps.agent.limits import SEVERITY_WEIGHTS
from antibody.contracts.group.schema import Group
from antibody.sources.grouping.rank import compute_recurrence_score, find_latest_timestamp


def find_group_severity_weight(group: Group) -> int:
    """Find the weight of the most severe finding of a group.

    Args:
        group: A group.

    Returns:
        The highest severity weight among its interpreted findings, zero when none is read.
    """
    return max(
        (
            SEVERITY_WEIGHTS[finding.interpretation.severity]
            for finding in group.findings
            if finding.interpretation is not None
        ),
        default=0,
    )


def rank_groups_by_severity_and_size(groups: tuple[Group, ...]) -> tuple[Group, ...]:
    """Order groups from the strongest to the weakest.

    Args:
        groups: Groups to order.

    Returns:
        Groups sorted by their worst severity, then weighted recurrence, then finding count,
        then most recent finding, then fingerprint so the order is stable between runs.
    """
    return tuple(
        sorted(
            groups,
            key=lambda group: (
                -find_group_severity_weight(group),
                -compute_recurrence_score(group),
                -len(group.findings),
                -find_latest_timestamp(group),
                group.fingerprint,
            ),
        )
    )


def select_strongest_groups(
    groups: tuple[Group, ...], seen_fingerprints: frozenset[str], groups_per_run: int
) -> tuple[Group, ...]:
    """Pick the strongest groups that were not seen unchanged, as many as the run may take.

    Args:
        groups: The recurring groups of the run.
        seen_fingerprints: Fingerprints already seen unchanged in state, or rejected.
        groups_per_run: How many groups this run may take.

    Returns:
        The strongest unseen groups, strongest first.
    """
    unseen = tuple(group for group in groups if group.fingerprint not in seen_fingerprints)

    return rank_groups_by_severity_and_size(unseen)[:groups_per_run]
