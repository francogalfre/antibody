def partition_indexes_by_label(labels: list[int]) -> tuple[tuple[int, ...], ...]:
    """Collect the positions that share a cluster label.

    Args:
        labels: A cluster label for each finding.

    Returns:
        One tuple of positions per cluster, ordered by the first position of each cluster.
    """
    positions_by_label: dict[int, list[int]] = {}

    for position, label in enumerate(labels):
        positions_by_label.setdefault(label, []).append(position)

    return tuple(tuple(positions) for positions in positions_by_label.values())
