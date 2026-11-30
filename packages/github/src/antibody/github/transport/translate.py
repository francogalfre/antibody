from githubkit.exception import (
    GitHubException,
    GraphQLFailed,
    PrimaryRateLimitExceeded,
    RateLimitExceeded,
    RequestFailed,
    RequestTimeout,
    SecondaryRateLimitExceeded,
)

from antibody.github.transport.errors import (
    GitHubRequestError,
    RateLimitExhaustedError,
    SecondaryRateLimitError,
    TransientGitHubError,
)
from antibody.github.transport.limits import (
    DEFAULT_SECONDARY_RATE_LIMIT_WAIT_IN_SECONDS,
    FIRST_SERVER_ERROR_STATUS_CODE,
    MAXIMUM_ERROR_BODY_CHARACTERS,
    MAXIMUM_RATE_LIMIT_WAIT_IN_SECONDS,
    TOO_MANY_REQUESTS_STATUS_CODE,
)


def is_status_code_transient(status_code: int) -> bool:
    """Tell whether a HTTP status code is worth retrying.

    Args:
        status_code: The response status code.

    Returns:
        True for server errors and for too many requests.
    """
    return (
        status_code >= FIRST_SERVER_ERROR_STATUS_CODE
        or status_code == TOO_MANY_REQUESTS_STATUS_CODE
    )


def read_retry_after_in_seconds(error: RateLimitExceeded) -> float:
    """Read how long GitHub asked to wait after a rate limit.

    Args:
        error: The rate limit exception.

    Returns:
        The retry-after seconds, or the default when GitHub sent none.
    """
    retry_after_in_seconds = error.retry_after.total_seconds()

    if retry_after_in_seconds <= 0:
        return DEFAULT_SECONDARY_RATE_LIMIT_WAIT_IN_SECONDS

    return retry_after_in_seconds


def translate_rate_limit(
    error: RateLimitExceeded,
) -> SecondaryRateLimitError | RateLimitExhaustedError:
    """Retry a short rate limit wait and fail fast on a long one.

    GraphQL reports both burst and quota limits inside a 200 response, so the wait GitHub asks
    for decides whether retrying in this run can help.

    Args:
        error: The rate limit exception.

    Returns:
        A retryable error for a short wait, or an exhausted error that names the wait.
    """
    retry_after_in_seconds = read_retry_after_in_seconds(error)

    if retry_after_in_seconds > MAXIMUM_RATE_LIMIT_WAIT_IN_SECONDS:
        minutes = round(retry_after_in_seconds / 60)
        return RateLimitExhaustedError(
            f"GitHub rate limit reached, it resets in {minutes} minutes.",
            retry_after_in_seconds,
        )

    return SecondaryRateLimitError(str(error), retry_after_in_seconds)


def describe_request_failure(error: RequestFailed) -> str:
    """Describe a failed request with the status code and the start of the GitHub message.

    Args:
        error: The failed request.

    Returns:
        The status code followed by the response body, cut to a short length.
    """
    body = error.response.text[:MAXIMUM_ERROR_BODY_CHARACTERS]

    return f"GitHub answered {error.response.status_code}: {body}"


def translate_failure(error: GitHubException) -> TransientGitHubError | GitHubRequestError:
    """Map a githubkit exception to this package's transient or permanent error.

    Args:
        error: The exception raised by githubkit.

    Returns:
        A transient error when retrying can help, otherwise a permanent request error.
    """
    match error:
        case GraphQLFailed():
            return GitHubRequestError(str(error))

        case SecondaryRateLimitExceeded() | PrimaryRateLimitExceeded():
            return translate_rate_limit(error)

        case RequestTimeout() | RateLimitExceeded():
            return TransientGitHubError(str(error))

        case RequestFailed() if is_status_code_transient(error.response.status_code):
            return TransientGitHubError(str(error))

        case RequestFailed():
            return GitHubRequestError(describe_request_failure(error))

        case _:
            return GitHubRequestError(str(error))
