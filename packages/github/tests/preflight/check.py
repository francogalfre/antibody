import pytest

from antibody.github.collect.limits import MAXIMUM_PULL_REQUESTS_PER_COLLECTION
from antibody.github.preflight.check import ensure_points_budget
from antibody.github.preflight.estimate import estimate_scan_points
from antibody.github.testing.fake import FakeGraphQLTransport
from antibody.github.transport.errors import RateLimitExhaustedError
from antibody.github.transport.schema import JsonObject


def build_response(remaining: int) -> JsonObject:
    return {
        "rateLimit": {
            "limit": 5000,
            "cost": 1,
            "remaining": remaining,
            "resetAt": "2026-11-12T10:36:00Z",
        }
    }


async def test_enough_points_lets_the_scan_start() -> None:
    required = estimate_scan_points(MAXIMUM_PULL_REQUESTS_PER_COLLECTION)
    transport = FakeGraphQLTransport([build_response(required)])

    await ensure_points_budget(transport, MAXIMUM_PULL_REQUESTS_PER_COLLECTION)

    assert len(transport.queries_sent) == 1


async def test_too_few_points_refuses_with_the_reset_time_in_utc() -> None:
    transport = FakeGraphQLTransport([build_response(remaining=0)])

    with pytest.raises(RateLimitExhaustedError) as raised:
        await ensure_points_budget(transport, MAXIMUM_PULL_REQUESTS_PER_COLLECTION)

    assert "GraphQL points budget" in str(raised.value)
    assert "2026-11-12 10:36 UTC" in str(raised.value)
    assert len(transport.queries_sent) == 1


def test_estimate_grows_with_the_pull_request_count() -> None:
    assert estimate_scan_points(20) == 2 * estimate_scan_points(10)
