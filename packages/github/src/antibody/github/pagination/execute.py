from datetime import datetime, timedelta

import structlog
from tenacity import AsyncRetrying

from antibody.github.pagination.limits import (
    MAXIMUM_RATE_LIMIT_WAIT_IN_SECONDS,
    MAXIMUM_SECONDARY_RATE_LIMIT_RETRIES,
    PAUSE_BETWEEN_GRAPHQL_REQUESTS_IN_SECONDS,
)
from antibody.github.pagination.message import describe_points_exhaustion
from antibody.github.pagination.ratelimit import compute_wait_in_seconds, read_rate_limit
from antibody.github.pagination.retry import execute_with_retry
from antibody.github.pagination.schema import Clock, RateLimit, Sleeper
from antibody.github.transport.errors import RateLimitExhaustedError, SecondaryRateLimitError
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
        self._has_sent_request = False

    def _build_exhaustion(self, reset_at: datetime) -> RateLimitExhaustedError:
        wait_in_seconds = (reset_at - self._clock.now()).total_seconds()

        return RateLimitExhaustedError(describe_points_exhaustion(reset_at), wait_in_seconds)

    async def _wait_before_request(self) -> None:
        if self._has_sent_request:
            await self._sleeper.sleep(PAUSE_BETWEEN_GRAPHQL_REQUESTS_IN_SECONDS)

        now = self._clock.now()
        wait_in_seconds = compute_wait_in_seconds(self._last_rate_limit, now)

        if wait_in_seconds > MAXIMUM_RATE_LIMIT_WAIT_IN_SECONDS:
            logger.error("github.rate_limit.exhausted", wait_in_seconds=wait_in_seconds)
            raise self._build_exhaustion(now + timedelta(seconds=wait_in_seconds))

        if wait_in_seconds > 0:
            logger.warning("github.rate_limit.backoff", wait_in_seconds=wait_in_seconds)
            await self._sleeper.sleep(wait_in_seconds)
            self._last_rate_limit = None

    def _log_rate_limit(self) -> None:
        if self._last_rate_limit is None:
            return

        logger.info(
            "github.rate_limit.status",
            remaining=self._last_rate_limit.remaining,
            cost=self._last_rate_limit.cost,
        )

    async def _wait_after_secondary_limit(self, error: SecondaryRateLimitError) -> None:
        wait_in_seconds = min(error.retry_after_in_seconds, MAXIMUM_RATE_LIMIT_WAIT_IN_SECONDS)

        logger.warning("github.secondary_rate_limit", wait_in_seconds=wait_in_seconds)
        await self._sleeper.sleep(wait_in_seconds)

    async def _send(self, query: str, variables: JsonObject) -> JsonObject:
        self._has_sent_request = True

        return await execute_with_retry(self._transport, self._retrying, query, variables)

    async def execute_graphql(self, query: str, variables: JsonObject) -> JsonObject:
        """Run a query, pausing between requests and honoring rate limit waits.

        Waits for the reset only when the primary budget is exhausted, and waits the
        retry-after GitHub sent when a secondary rate limit answers.

        Args:
            query: The GraphQL document.
            variables: The query variables.

        Returns:
            The `data` object of the response.

        Raises:
            RateLimitExhaustedError: When the GraphQL points budget resets later than the
                maximum wait. The message names the reset time in UTC.
            SecondaryRateLimitError: When the secondary limit still answers after the
                last allowed retry.
        """
        retries_left = MAXIMUM_SECONDARY_RATE_LIMIT_RETRIES

        while True:
            await self._wait_before_request()

            try:
                response = await self._send(query, variables)

            except RateLimitExhaustedError as error:
                reset_at = self._clock.now() + timedelta(seconds=error.retry_after_in_seconds)
                raise self._build_exhaustion(reset_at) from error

            except SecondaryRateLimitError as error:
                if retries_left == 0:
                    raise

                retries_left -= 1
                await self._wait_after_secondary_limit(error)
                continue

            self._last_rate_limit = read_rate_limit(response)
            self._log_rate_limit()

            return response
