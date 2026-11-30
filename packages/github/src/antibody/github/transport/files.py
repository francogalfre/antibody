import base64

from githubkit import GitHub, TokenAuthStrategy
from githubkit.exception import GitHubException, RequestFailed
from githubkit.typing import Missing
from githubkit.utils import UNSET
from githubkit_schemas.latest.models import ContentFile

from antibody.github.transport.limits import NOT_FOUND_STATUS_CODE
from antibody.github.transport.repository import split_repository
from antibody.github.transport.translate import translate_failure

BLOB_ENTRY_TYPE = "blob"


class GitHubKitFileTransport:
    def __init__(self, client: GitHub[TokenAuthStrategy]) -> None:
        self._client = client

    async def read_default_branch_name(self, repository: str) -> str:
        """Return the default branch name of a repository."""
        owner, name = split_repository(repository)

        try:
            response = await self._client.rest.repos.async_get(owner, name)

        except GitHubException as error:
            raise translate_failure(error) from error

        return response.parsed_data.default_branch

    async def read_tree_paths(self, repository: str, branch_name: str) -> tuple[str, ...]:
        """Return every file path in the tree of a branch."""
        owner, name = split_repository(repository)

        try:
            response = await self._client.rest.git.async_get_tree(
                owner, name, branch_name, recursive="1"
            )

        except GitHubException as error:
            raise translate_failure(error) from error

        return tuple(
            entry.path for entry in response.parsed_data.tree if entry.type == BLOB_ENTRY_TYPE
        )

    async def read_file_text(self, repository: str, path: str) -> str | None:
        """Return the text of a file on the default branch, or None when it is not a file."""
        return await self._read_text(repository, path, UNSET)

    async def read_branch_file_text(
        self, repository: str, branch_name: str, path: str
    ) -> str | None:
        """Return the text of a file on a branch, or None when the file or the branch is missing."""
        return await self._read_text(repository, path, branch_name)

    async def _read_text(self, repository: str, path: str, reference: Missing[str]) -> str | None:
        owner, name = split_repository(repository)

        try:
            response = await self._client.rest.repos.async_get_content(
                owner, name, path, ref=reference
            )

        except RequestFailed as error:
            if error.response.status_code == NOT_FOUND_STATUS_CODE:
                return None

            raise translate_failure(error) from error

        match response.parsed_data:
            case ContentFile() as file:
                return base64.b64decode(file.content).decode("utf-8")

            case _:
                return None
