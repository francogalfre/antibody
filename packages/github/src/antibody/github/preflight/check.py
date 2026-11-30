from antibody.github.pagination.message import describe_points_shortage
from antibody.github.pagination.ratelimit import read_rate_limit
from antibody.github.preflight.estimate import estimate_scan_points
from antibody.github.preflight.limits import POINTS_BUDGET_QUERY
from antibody.github.transport.errors import RateLimitExhaustedError
from antibody.github.transport.schema import GraphQLTransport


async def ensure_points_budget(transport: GraphQLTransport, pull_request_count: int) -> None:
    """Refuse to start a scan the GraphQL points budget cannot finish.

    Costs one point.

    Args:
        transport: The GraphQL transport.
        pull_request_count: How many pull requests the scan reads at most.

    Raises:
        RateLimitExhaustedError: When fewer points remain than the scan is estimated to
            need. The message names the GraphQL points budget and the reset time in UTC.
    """
    response = await transport.execute_graphql(POINTS_BUDGET_QUERY, {})
    rate_limit = read_rate_limit(response)
    required = estimate_scan_points(pull_request_count)

    if rate_limit is None or rate_limit.remaining >= required:
        return

    message = describe_points_shortage(rate_limit.remaining, required, rate_limit.reset_at)

    raise RateLimitExhaustedError(message, retry_after_in_seconds=0.0)
