from antibody.contracts.group.schema import Group


def find_latest_timestamp(group: Group) -> float:
    """Find when the most recent finding of a group was created.

    Args:
        group: A group.

    Returns:
        The creation time of its newest finding, in seconds since the epoch.
    """
    return max(finding.created_at for finding in group.findings).timestamp()


def rank_groups_by_recurrence(groups: tuple[Group, ...]) -> tuple[Group, ...]:
    """Order groups from the most to the least recurring.

    Args:
        groups: Groups to order.

    Returns:
        Groups sorted by pull request count, then most recent finding, then finding count,
        then fingerprint so the order is stable between runs.
    """
    return tuple(
        sorted(
            groups,
            key=lambda group: (
                -group.pull_request_count,
                -find_latest_timestamp(group),
                -len(group.findings),
                group.fingerprint,
            ),
        )
    )
