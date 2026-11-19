from antibody.contracts.group.schema import Group


def rank_groups_by_recurrence(groups: tuple[Group, ...]) -> tuple[Group, ...]:
    """Order groups from the most to the least recurring.

    Args:
        groups: Groups to order.

    Returns:
        Groups sorted by pull request count, then finding count, then fingerprint so the
        order is stable between runs.
    """
    return tuple(
        sorted(
            groups,
            key=lambda group: (-group.pull_request_count, -len(group.findings), group.fingerprint),
        )
    )
