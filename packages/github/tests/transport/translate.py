from datetime import timedelta

import httpx2 as httpx
from githubkit.exception import (
    PrimaryRateLimitExceeded,
    RateLimitExceeded,
    SecondaryRateLimitExceeded,
)
from githubkit.response import Response

from antibody.github.transport.errors import (
    RateLimitExhaustedError,
    SecondaryRateLimitError,
    TransientGitHubError,
)
from antibody.github.transport.translate import is_status_code_transient, translate_failure

GRAPHQL_REQUEST = httpx.Request("POST", "https://api.github.com/graphql")


def build_response() -> Response[None]:
    return Response(httpx.Response(403, request=GRAPHQL_REQUEST), None)


def test_server_errors_are_transient() -> None:
    assert is_status_code_transient(502)


def test_too_many_requests_is_transient() -> None:
    assert is_status_code_transient(429)


def test_not_found_is_permanent() -> None:
    assert not is_status_code_transient(404)


def test_secondary_rate_limit_keeps_the_retry_after_seconds() -> None:
    error = SecondaryRateLimitExceeded(build_response(), timedelta(seconds=45))

    translated = translate_failure(error)

    assert isinstance(translated, SecondaryRateLimitError)
    assert translated.retry_after_in_seconds == 45.0


def test_secondary_rate_limit_without_retry_after_waits_sixty_seconds() -> None:
    error = SecondaryRateLimitExceeded(build_response(), timedelta(seconds=0))

    translated = translate_failure(error)

    assert isinstance(translated, SecondaryRateLimitError)
    assert translated.retry_after_in_seconds == 60.0


def test_primary_rate_limit_is_a_plain_transient_error() -> None:
    translated = translate_failure(RateLimitExceeded(build_response(), timedelta(seconds=5)))

    assert isinstance(translated, TransientGitHubError)
    assert not isinstance(translated, SecondaryRateLimitError)


def test_graphql_rate_limit_with_a_short_wait_is_retried() -> None:
    error = PrimaryRateLimitExceeded(build_response(), timedelta(seconds=30))

    translated = translate_failure(error)

    assert isinstance(translated, SecondaryRateLimitError)
    assert translated.retry_after_in_seconds == 30.0


def test_rate_limit_with_a_long_wait_fails_fast_with_the_reset_time() -> None:
    error = PrimaryRateLimitExceeded(build_response(), timedelta(seconds=2650))

    translated = translate_failure(error)

    assert isinstance(translated, RateLimitExhaustedError)
    assert "44 minutes" in str(translated)
