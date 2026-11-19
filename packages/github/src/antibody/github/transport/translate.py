from githubkit.exception import (
    GitHubException,
    GraphQLFailed,
    RateLimitExceeded,
    RequestFailed,
    RequestTimeout,
)

from antibody.github.transport.errors import GitHubRequestError, TransientGitHubError
from antibody.github.transport.limits import (
    FIRST_SERVER_ERROR_STATUS_CODE,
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

        case RequestTimeout() | RateLimitExceeded():
            return TransientGitHubError(str(error))

        case RequestFailed() if is_status_code_transient(error.response.status_code):
            return TransientGitHubError(str(error))

        case _:
            return GitHubRequestError(str(error))
