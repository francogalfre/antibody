from antibody.github.preflight.limits import ESTIMATED_POINTS_PER_PULL_REQUEST


def estimate_scan_points(pull_request_count: int) -> int:
    """Estimate the GraphQL points a scan of some pull requests costs.

    Args:
        pull_request_count: How many pull requests the scan reads at most.

    Returns:
        The points all collectors spend on one pull request, times the count.
    """
    return pull_request_count * ESTIMATED_POINTS_PER_PULL_REQUEST
