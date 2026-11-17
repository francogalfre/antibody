from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from antibody.github.pagination.schema import RetryPolicy, Sleeper
from antibody.github.transport.errors import TransientGitHubError
from antibody.github.transport.schema import GraphQLTransport, JsonObject


def build_retrying(policy: RetryPolicy, sleeper: Sleeper) -> AsyncRetrying:
    """Build the tenacity policy that retries transient errors with exponential backoff.

    Args:
        policy: Attempts and wait bounds.
        sleeper: The sleeper used between attempts.

    Returns:
        A configured retrying object.
    """
    return AsyncRetrying(
        retry=retry_if_exception_type(TransientGitHubError),
        stop=stop_after_attempt(policy.maximum_attempts),
        wait=wait_exponential(
            multiplier=policy.base_wait_in_seconds, max=policy.maximum_wait_in_seconds
        ),
        sleep=sleeper.sleep,
        reraise=True,
    )


async def execute_with_retry(
    transport: GraphQLTransport,
    retrying: AsyncRetrying,
    query: str,
    variables: JsonObject,
) -> JsonObject:
    """Run a GraphQL query, retrying transient errors.

    Args:
        transport: The transport that sends the query.
        retrying: The retry policy.
        query: The GraphQL document.
        variables: The query variables.

    Returns:
        The `data` object of the response.

    Raises:
        TransientGitHubError: When every attempt failed.
    """
    return await retrying(transport.execute_graphql, query, variables)
