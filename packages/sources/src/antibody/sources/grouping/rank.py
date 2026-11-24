from antibody.contracts.group.schema import Group
from antibody.sources.grouping.weights import (
    AGENT_AUTHORED_PULL_REQUEST_WEIGHT,
    PULL_REQUEST_WEIGHT,
)


def find_latest_timestamp(group: Group) -> float:
    """Find when the most recent finding of a group was created.

    Args:
        group: A group.

    Returns:
        The creation time of its newest finding, in seconds since the epoch.
    """
    return max(finding.created_at for finding in group.findings).timestamp()


def compute_recurrence_score(group: Group) -> float:
    """Count the pull requests of a group, agent authored ones weighing more.

    Args:
        group: A group.

    Returns:
        The pull request count plus the extra weight of every agent authored pull request.
    """
    agent_pull_requests = {
        finding.pull_request_number for finding in group.findings if finding.is_agent_authored
    }
    extra_weight = AGENT_AUTHORED_PULL_REQUEST_WEIGHT - PULL_REQUEST_WEIGHT

    return group.pull_request_count + extra_weight * len(agent_pull_requests)


def rank_groups_by_recurrence(groups: tuple[Group, ...]) -> tuple[Group, ...]:
    """Order groups from the most to the least recurring.

    Args:
        groups: Groups to order.

    Returns:
        Groups sorted by weighted pull request count, then most recent finding, then finding
        count, then fingerprint so the order is stable between runs.
    """
    return tuple(
        sorted(
            groups,
            key=lambda group: (
                -compute_recurrence_score(group),
                -find_latest_timestamp(group),
                -len(group.findings),
                group.fingerprint,
            ),
        )
    )
