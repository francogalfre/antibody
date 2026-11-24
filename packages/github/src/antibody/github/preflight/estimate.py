import math

from antibody.github.pagination.limits import PULL_REQUESTS_PER_PAGE
from antibody.github.preflight.limits import ESTIMATED_POINTS_PER_PULL_REQUEST_PAGE


def estimate_scan_points(pull_request_count: int) -> int:
    """Estimate the GraphQL points a scan of some pull requests costs.

    Args:
        pull_request_count: How many pull requests the scan reads at most.

    Returns:
        Pages of pull requests times the points all collectors spend on one page.
    """
    page_count = math.ceil(pull_request_count / PULL_REQUESTS_PER_PAGE)

    return page_count * ESTIMATED_POINTS_PER_PULL_REQUEST_PAGE
