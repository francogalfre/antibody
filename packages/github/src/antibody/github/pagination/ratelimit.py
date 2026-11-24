from datetime import datetime

from antibody.github.pagination.limits import MINIMUM_REMAINING_RATE_LIMIT_POINTS
from antibody.github.pagination.schema import RateLimit
from antibody.github.transport.errors import RateLimitExhaustedError
from antibody.github.transport.schema import JsonObject

RATE_LIMIT_FIELD = "rateLimit"


def read_rate_limit(response: JsonObject) -> RateLimit | None:
    """Read the rate limit block a query asked for.

    Args:
        response: The `data` object of a GraphQL response.

    Returns:
        The rate limit, or None when the query did not select it.
    """
    block = response.get(RATE_LIMIT_FIELD)

    if block is None:
        return None

    return RateLimit.model_validate(block)


def compute_wait_in_seconds(rate_limit: RateLimit | None, now: datetime) -> float:
    """Tell how long to wait before the next request.

    Args:
        rate_limit: The last known rate limit, if any.
        now: The current time.

    Returns:
        Zero while the budget is healthy, otherwise the seconds until the reset.
    """
    if rate_limit is None or rate_limit.remaining >= MINIMUM_REMAINING_RATE_LIMIT_POINTS:
        return 0.0

    seconds_until_reset = (rate_limit.reset_at - now).total_seconds()

    return max(seconds_until_reset, 0.0)


def build_exhausted_error(wait_in_seconds: float) -> RateLimitExhaustedError:
    """Build the error that tells the budget resets too late to wait for.

    Args:
        wait_in_seconds: The seconds until the reset.

    Returns:
        An error that names the wait in minutes.
    """
    minutes = round(wait_in_seconds / 60)

    return RateLimitExhaustedError(f"GitHub rate limit reached, it resets in {minutes} minutes.")
