from datetime import UTC, datetime

from antibody.github.pagination.execute import BudgetedTransport
from antibody.github.pagination.retry import build_retrying
from antibody.github.pagination.schema import RetryPolicy
from antibody.github.testing.fake import FakeClock, FakeGraphQLTransport, FakeSleeper
from antibody.github.transport.schema import JsonObject

NOW = datetime(2026, 11, 12, 10, 0, tzinfo=UTC)


def build_response(remaining: int) -> JsonObject:
    return {"rateLimit": {"remaining": remaining, "cost": 1, "resetAt": "2026-11-12T10:02:00Z"}}


def build_budgeted(transport: FakeGraphQLTransport, sleeper: FakeSleeper) -> BudgetedTransport:
    return BudgetedTransport(
        transport, build_retrying(RetryPolicy(), sleeper), sleeper, FakeClock(NOW)
    )


async def test_low_budget_waits_until_the_reset_before_the_next_request() -> None:
    sleeper = FakeSleeper()

    budgeted = build_budgeted(
        FakeGraphQLTransport([build_response(remaining=3), build_response(remaining=5000)]),
        sleeper,
    )

    await budgeted.execute_graphql("query", {})
    await budgeted.execute_graphql("query", {})

    assert sleeper.durations_in_seconds == [120.0]


async def test_healthy_budget_never_waits() -> None:
    sleeper = FakeSleeper()

    budgeted = build_budgeted(
        FakeGraphQLTransport([build_response(remaining=4000), build_response(remaining=3999)]),
        sleeper,
    )

    await budgeted.execute_graphql("query", {})
    await budgeted.execute_graphql("query", {})

    assert sleeper.durations_in_seconds == []


async def test_response_without_rate_limit_is_accepted() -> None:
    budgeted = build_budgeted(FakeGraphQLTransport([{}, {}]), FakeSleeper())

    await budgeted.execute_graphql("query", {})

    assert await budgeted.execute_graphql("query", {}) == {}
