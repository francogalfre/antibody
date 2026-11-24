from collections.abc import Mapping

from pydantic import SecretStr

from antibody.github.client.app import issue_installation_token
from antibody.github.client.defaults import (
    APP_IDENTIFIER_ENVIRONMENT_KEY,
    APP_PRIVATE_KEY_ENVIRONMENT_KEY,
    CREDENTIAL_ENVIRONMENT_KEY,
)
from antibody.github.client.schema import GitHubAppSettings, GitHubClient, GitHubSettings
from antibody.github.client.service import TransportGitHubClient
from antibody.github.pagination.execute import BudgetedTransport
from antibody.github.pagination.retry import build_retrying
from antibody.github.pagination.schema import RetryPolicy
from antibody.github.pagination.system import AsyncioSleeper, SystemClock
from antibody.github.transport.app import GitHubKitAppTransport
from antibody.github.transport.factory import build_githubkit_transports
from antibody.github.transport.schema import TransportBundle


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


def load_app_settings(environment: Mapping[str, str]) -> GitHubAppSettings:
    """Read the GitHub App id and private key from an environment mapping.

    Args:
        environment: The environment variables, injected by the caller.

    Returns:
        The validated settings. The private key never appears in repr or logs.

    Raises:
        ValidationError: When the app id or the private key is missing.
    """
    return GitHubAppSettings.model_validate(
        {
            "github_app_id": environment.get(APP_IDENTIFIER_ENVIRONMENT_KEY),
            "github_app_private_key": environment.get(APP_PRIVATE_KEY_ENVIRONMENT_KEY),
        }
    )


def build_client(token: SecretStr) -> GitHubClient:
    """Build a client that authenticates every request with a token.

    Args:
        token: A GitHub token or an installation token.

    Returns:
        A client that retries transient errors and backs off near the rate limit.
    """
    general, pull_requests, files = build_githubkit_transports(token.get_secret_value())
    sleeper = AsyncioSleeper()

    budgeted = BudgetedTransport(
        general, build_retrying(RetryPolicy(), sleeper), sleeper, SystemClock()
    )

    return TransportGitHubClient(TransportBundle(budgeted, general, pull_requests, files))


def authenticate(settings: GitHubSettings) -> GitHubClient:
    """Build a client authenticated with the token in the settings.

    Args:
        settings: The GitHub settings.

    Returns:
        A client that retries transient errors and backs off near the rate limit.
    """
    return build_client(settings.github_token)


async def request_installation_token(settings: GitHubAppSettings, repository: str) -> SecretStr:
    """Mint an installation token for one repository.

    Args:
        settings: The GitHub App id and private key.
        repository: The repository as `owner/name`.

    Returns:
        The token, limited to contents and pull requests write on that repository.
    """
    transport = GitHubKitAppTransport.from_credentials(
        settings.github_app_id, settings.github_app_private_key.get_secret_value()
    )

    return await issue_installation_token(transport, repository)


async def authenticate_as_app(settings: GitHubAppSettings, repository: str) -> GitHubClient:
    """Build a client authenticated with an installation token for one repository.

    Args:
        settings: The GitHub App id and private key.
        repository: The repository as `owner/name`.

    Returns:
        A client limited to the repository the installation token covers.
    """
    token = await request_installation_token(settings, repository)

    return build_client(token)
