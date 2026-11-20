from pydantic import SecretStr

from antibody.github.client.authenticate import authenticate
from antibody.github.client.schema import GitHubClient, GitHubSettings


def connect_with_token(token: SecretStr) -> GitHubClient:
    """Build the GitHub client for one token."""
    return authenticate(GitHubSettings(github_token=token))
