from collections.abc import Mapping

from antibody.github.client.defaults import CREDENTIAL_ENVIRONMENT_KEY
from antibody.github.client.schema import GitHubClient, GitHubSettings
from antibody.github.client.service import TransportGitHubClient
from antibody.github.pagination.execute import BudgetedTransport
from antibody.github.pagination.retry import build_retrying
from antibody.github.pagination.schema import RetryPolicy
from antibody.github.pagination.system import AsyncioSleeper, SystemClock
from antibody.github.transport.adapter import GitHubKitTransport


def load_settings(environment: Mapping[str, str]) -> GitHubSettings:
    """Read the GitHub token from the `GITHUB_TOKEN` entry of an environment mapping.

    Args:
        environment: The environment variables, injected by the caller.

    Returns:
        The validated settings.

    Raises:
        ValidationError: When `GITHUB_TOKEN` is missing.
    """
    return GitHubSettings.model_validate(
        {"github_token": environment.get(CREDENTIAL_ENVIRONMENT_KEY)}
    )


def authenticate(settings: GitHubSettings) -> GitHubClient:
    """Build a client authenticated with the token in the settings.

    Args:
        settings: The GitHub settings.

    Returns:
        A client that retries transient errors and backs off near the rate limit.
    """
    transport = GitHubKitTransport.from_token(settings.github_token.get_secret_value())
    sleeper = AsyncioSleeper()

    budgeted = BudgetedTransport(
        transport, build_retrying(RetryPolicy(), sleeper), sleeper, SystemClock()
    )

    return TransportGitHubClient(budgeted, transport)
