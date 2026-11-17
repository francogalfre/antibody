import pytest

from antibody.github.pagination.retry import build_retrying, execute_with_retry
from antibody.github.pagination.schema import RetryPolicy
from antibody.github.testing.fake import FakeGraphQLTransport, FakeSleeper
from antibody.github.transport.errors import GitHubRequestError, TransientGitHubError

POLICY = RetryPolicy(maximum_attempts=3, base_wait_in_seconds=1.0, maximum_wait_in_seconds=4.0)


async def test_transient_error_is_retried_until_success() -> None:
    sleeper = FakeSleeper()

    transport = FakeGraphQLTransport(
        [TransientGitHubError("502"), TransientGitHubError("502"), {"ok": True}]
    )

    response = await execute_with_retry(transport, build_retrying(POLICY, sleeper), "query", {})

    assert response == {"ok": True}
    assert len(sleeper.durations_in_seconds) == 2


async def test_transient_error_is_raised_after_the_last_attempt() -> None:
    transport = FakeGraphQLTransport([TransientGitHubError("502")] * 3)

    with pytest.raises(TransientGitHubError):
        await execute_with_retry(transport, build_retrying(POLICY, FakeSleeper()), "query", {})

    assert len(transport.variables_sent) == 3


async def test_permanent_error_is_not_retried() -> None:
    transport = FakeGraphQLTransport([GitHubRequestError("404"), {"ok": True}])

    with pytest.raises(GitHubRequestError):
        await execute_with_retry(transport, build_retrying(POLICY, FakeSleeper()), "query", {})

    assert len(transport.variables_sent) == 1
