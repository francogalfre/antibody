from datetime import UTC, datetime

import pytest

from antibody.github.pagination.execute import BudgetedTransport
from antibody.github.pagination.retry import build_retrying
from antibody.github.pagination.schema import RetryPolicy
from antibody.github.testing.fake import FakeClock, FakeGraphQLTransport, FakeSleeper
from antibody.github.transport.errors import RateLimitExhaustedError, SecondaryRateLimitError
from antibody.github.transport.schema import JsonObject

NOW = datetime(2026, 11, 12, 10, 0, tzinfo=UTC)


def build_response(remaining: int, reset_at: str = "2026-11-12T10:02:00Z") -> JsonObject:
    return {"rateLimit": {"remaining": remaining, "cost": 1, "resetAt": reset_at}}


def build_budgeted(transport: FakeGraphQLTransport, sleeper: FakeSleeper) -> BudgetedTransport:
    return BudgetedTransport(
        transport, build_retrying(RetryPolicy(), sleeper), sleeper, FakeClock(NOW)
    )


async def test_low_budget_waits_until_the_reset_before_the_next_request() -> None:
    sleeper = FakeSleeper()

    budgeted = build_budgeted(
        FakeGraphQLTransport([build_response(remaining=0), build_response(remaining=5000)]),
        sleeper,
    )

    await budgeted.execute_graphql("query", {})
    await budgeted.execute_graphql("query", {})

    assert sleeper.durations_in_seconds == [1.0, 120.0]


async def test_healthy_budget_never_waits() -> None:
    sleeper = FakeSleeper()

    budgeted = build_budgeted(
        FakeGraphQLTransport([build_response(remaining=4000), build_response(remaining=3999)]),
        sleeper,
    )

    await budgeted.execute_graphql("query", {})
    await budgeted.execute_graphql("query", {})

    assert sleeper.durations_in_seconds == [1.0]


async def test_response_without_rate_limit_is_accepted() -> None:
    budgeted = build_budgeted(FakeGraphQLTransport([{}, {}]), FakeSleeper())

    await budgeted.execute_graphql("query", {})

    assert await budgeted.execute_graphql("query", {}) == {}


async def test_low_but_not_exhausted_budget_never_waits_for_the_reset() -> None:
    sleeper = FakeSleeper()

    budgeted = build_budgeted(
        FakeGraphQLTransport([build_response(remaining=150), build_response(remaining=120)]),
        sleeper,
    )

    await budgeted.execute_graphql("query", {})
    await budgeted.execute_graphql("query", {})

    assert sleeper.durations_in_seconds == [1.0]


async def test_secondary_rate_limit_waits_the_retry_after_and_retries() -> None:
    sleeper = FakeSleeper()

    budgeted = build_budgeted(
        FakeGraphQLTransport([SecondaryRateLimitError("limited", 60.0), {"ok": True}]), sleeper
    )

    assert await budgeted.execute_graphql("query", {}) == {"ok": True}
    assert sleeper.durations_in_seconds == [60.0, 1.0]


async def test_secondary_rate_limit_is_raised_after_the_last_retry() -> None:
    failures = [SecondaryRateLimitError("limited", 60.0)] * 4
    transport = FakeGraphQLTransport(failures)
    budgeted = build_budgeted(transport, FakeSleeper())

    with pytest.raises(SecondaryRateLimitError):
        await budgeted.execute_graphql("query", {})

    assert len(transport.variables_sent) == 4


async def test_requests_are_paused_one_second_apart() -> None:
    sleeper = FakeSleeper()
    budgeted = build_budgeted(FakeGraphQLTransport([{}, {}, {}]), sleeper)

    for _ in range(3):
        await budgeted.execute_graphql("query", {})

    assert sleeper.durations_in_seconds == [1.0, 1.0]


async def test_exhausted_points_budget_names_the_graphql_budget_and_reset_in_utc() -> None:
    exhausted = RateLimitExhaustedError("GitHub rate limit reached", 2160.0)
    budgeted = build_budgeted(FakeGraphQLTransport([exhausted]), FakeSleeper())

    with pytest.raises(RateLimitExhaustedError) as raised:
        await budgeted.execute_graphql("query", {})

    assert "GraphQL points budget" in str(raised.value)
    assert "2026-11-12 10:36 UTC" in str(raised.value)


async def test_zero_points_with_a_far_reset_stops_instead_of_waiting() -> None:
    far_reset: JsonObject = {
        "rateLimit": {"remaining": 0, "cost": 1, "resetAt": "2026-11-12T10:36:00Z"}
    }
    sleeper = FakeSleeper()
    budgeted = build_budgeted(FakeGraphQLTransport([far_reset]), sleeper)

    await budgeted.execute_graphql("query", {})

    with pytest.raises(RateLimitExhaustedError) as raised:
        await budgeted.execute_graphql("query", {})

    assert "2026-11-12 10:36 UTC" in str(raised.value)
    assert sleeper.durations_in_seconds == [1.0]


async def test_budget_below_the_floor_with_a_distant_reset_fails_instead_of_waiting() -> None:
    transport = FakeGraphQLTransport(
        [build_response(remaining=50, reset_at="2026-11-12T10:39:00Z"), {}]
    )
    budgeted = build_budgeted(transport, FakeSleeper())

    await budgeted.execute_graphql("query", {})

    with pytest.raises(RateLimitExhaustedError, match="2026-11-12 10:39 UTC"):
        await budgeted.execute_graphql("query", {})

    assert len(transport.variables_sent) == 1
