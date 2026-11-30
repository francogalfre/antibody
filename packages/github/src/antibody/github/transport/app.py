from githubkit import AppAuthStrategy, GitHub
from githubkit.exception import GitHubException

from antibody.github.transport.repository import split_repository
from antibody.github.transport.translate import translate_failure


class GitHubKitAppTransport:
    def __init__(self, client: GitHub[AppAuthStrategy]) -> None:
        self._client = client

    @classmethod
    def from_credentials(cls, app_id: str, private_key: str) -> "GitHubKitAppTransport":
        """Build a transport that authenticates as a GitHub App.

        Args:
            app_id: The GitHub App id.
            private_key: The PEM private key of the app.

        Returns:
            A transport backed by githubkit.
        """
        return cls(GitHub(AppAuthStrategy(app_id, private_key)))

    async def read_installation_id(self, repository: str) -> int:
        """Return the id of the app installation that covers a repository."""
        owner, name = split_repository(repository)

        try:
            response = await self._client.rest.apps.async_get_repo_installation(owner, name)

        except GitHubException as error:
            raise translate_failure(error) from error

        return response.parsed_data.id

    async def create_installation_token(self, installation_id: int, repository: str) -> str:
        """Create an installation token for one repository and two permissions."""
        _, name = split_repository(repository)

        try:
            response = await self._client.rest.apps.async_create_installation_access_token(
                installation_id,
                data={
                    "repositories": [name],
                    "permissions": {"contents": "write", "pull_requests": "write"},
                },
            )

        except GitHubException as error:
            raise translate_failure(error) from error

        return response.parsed_data.token
