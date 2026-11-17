import structlog
from tenacity import AsyncRetrying

from antibody.github.pagination.ratelimit import compute_wait_in_seconds, read_rate_limit
from antibody.github.pagination.retry import execute_with_retry
from antibody.github.pagination.schema import Clock, RateLimit, Sleeper
from antibody.github.transport.schema import GraphQLTransport, JsonObject

logger = structlog.get_logger()


class BudgetedTransport:
    def __init__(
        self,
        transport: GraphQLTransport,
        retrying: AsyncRetrying,
        sleeper: Sleeper,
        clock: Clock,
    ) -> None:
        self._transport = transport
        self._retrying = retrying
        self._sleeper = sleeper
        self._clock = clock
        self._last_rate_limit: RateLimit | None = None

    async def execute_graphql(self, query: str, variables: JsonObject) -> JsonObject:
        """Run a query after backing off when the rate limit budget is low.

        Args:
            query: The GraphQL document.
            variables: The query variables.

        Returns:
            The `data` object of the response.
        """
        wait_in_seconds = compute_wait_in_seconds(self._last_rate_limit, self._clock.now())

        if wait_in_seconds > 0:
            logger.warning("github.rate_limit.backoff", wait_in_seconds=wait_in_seconds)
            await self._sleeper.sleep(wait_in_seconds)

        response = await execute_with_retry(self._transport, self._retrying, query, variables)
        self._last_rate_limit = read_rate_limit(response)

        return response
