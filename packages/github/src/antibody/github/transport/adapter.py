from githubkit import GitHub, TokenAuthStrategy
from githubkit.exception import GitHubException, RequestFailed
from githubkit.utils import UNSET
from githubkit_schemas.latest.types import ReposOwnerRepoGitTreesPostBodyPropTreeItemsType

from antibody.github.publish.schema import (
    BranchReference,
    CommitCreation,
    FileChange,
    OpenedPullRequest,
    PullRequestRequest,
    TreeRequest,
)
from antibody.github.transport.limits import NOT_FOUND_STATUS_CODE
from antibody.github.transport.repository import split_repository
from antibody.github.transport.schema import JsonObject
from antibody.github.transport.translate import translate_failure

REGULAR_FILE_MODE = "100644"


def build_tree_entry(change: FileChange) -> ReposOwnerRepoGitTreesPostBodyPropTreeItemsType:
    """Turn a file change into a git tree entry. A missing content deletes the file.

    Args:
        change: The file change.

    Returns:
        The tree entry sent to the git data API.
    """
    if change.content is None:
        return {"path": change.path, "mode": REGULAR_FILE_MODE, "type": "blob", "sha": None}

    return {
        "path": change.path,
        "mode": REGULAR_FILE_MODE,
        "type": "blob",
        "content": change.content,
    }


class GitHubKitTransport:
    def __init__(self, client: GitHub[TokenAuthStrategy]) -> None:
        self._client = client

    async def execute_graphql(self, query: str, variables: JsonObject) -> JsonObject:
        """Run one GraphQL query.

        Args:
            query: The GraphQL document.
            variables: The query variables.

        Returns:
            The `data` object of the response.

        Raises:
            TransientGitHubError: When a retry can succeed.
            GitHubRequestError: When the request can never succeed as sent.
        """
        try:
            return await self._client.async_graphql(query, variables)

        except GitHubException as error:
            raise translate_failure(error) from error

    async def read_branch_head_sha(self, repository: str, branch_name: str) -> str:
        """Return the commit sha a branch points at."""
        owner, name = split_repository(repository)

        try:
            response = await self._client.rest.git.async_get_ref(
                owner, name, f"heads/{branch_name}"
            )

        except GitHubException as error:
            raise translate_failure(error) from error

        return response.parsed_data.object_.sha

    async def find_branch_head_sha(self, repository: str, branch_name: str) -> str | None:
        """Return the commit sha a branch points at, or None when the branch does not exist."""
        owner, name = split_repository(repository)

        try:
            response = await self._client.rest.git.async_get_ref(
                owner, name, f"heads/{branch_name}"
            )

        except RequestFailed as error:
            if error.response.status_code == NOT_FOUND_STATUS_CODE:
                return None

            raise translate_failure(error) from error

        return response.parsed_data.object_.sha

    async def read_commit_tree_sha(self, repository: str, commit_sha: str) -> str:
        """Return the tree sha of a commit."""
        owner, name = split_repository(repository)

        try:
            response = await self._client.rest.git.async_get_commit(owner, name, commit_sha)

        except GitHubException as error:
            raise translate_failure(error) from error

        return response.parsed_data.tree.sha

    async def create_branch_reference(self, reference: BranchReference) -> None:
        """Create a branch pointing at a commit."""
        owner, name = split_repository(reference.repository)

        try:
            await self._client.rest.git.async_create_ref(
                owner, name, ref=f"refs/heads/{reference.branch_name}", sha=reference.commit_sha
            )

        except GitHubException as error:
            raise translate_failure(error) from error

    async def move_branch_reference(self, reference: BranchReference) -> None:
        """Point an existing branch at a commit."""
        owner, name = split_repository(reference.repository)

        try:
            await self._client.rest.git.async_update_ref(
                owner, name, f"heads/{reference.branch_name}", sha=reference.commit_sha
            )

        except GitHubException as error:
            raise translate_failure(error) from error

    async def create_tree(self, request: TreeRequest) -> str:
        """Create a tree from file changes and return its sha."""
        owner, name = split_repository(request.repository)
        entries = [build_tree_entry(change) for change in request.files]

        try:
            response = await self._client.rest.git.async_create_tree(
                owner,
                name,
                tree=entries,
                base_tree=UNSET if request.base_tree_sha is None else request.base_tree_sha,
            )

        except GitHubException as error:
            raise translate_failure(error) from error

        return response.parsed_data.sha

    async def create_commit(self, creation: CommitCreation) -> str:
        """Create a commit and return its sha."""
        owner, name = split_repository(creation.repository)

        try:
            response = await self._client.rest.git.async_create_commit(
                owner,
                name,
                message=creation.message,
                tree=creation.tree_sha,
                parents=[] if creation.parent_sha is None else [creation.parent_sha],
            )

        except GitHubException as error:
            raise translate_failure(error) from error

        return response.parsed_data.sha

    async def create_pull_request(self, request: PullRequestRequest) -> OpenedPullRequest:
        """Open a pull request."""
        owner, name = split_repository(request.repository)

        try:
            response = await self._client.rest.pulls.async_create(
                owner,
                name,
                title=request.title,
                body=request.body,
                head=request.head_branch,
                base=request.base_branch,
            )

        except GitHubException as error:
            raise translate_failure(error) from error

        return OpenedPullRequest(
            number=response.parsed_data.number, url=response.parsed_data.html_url
        )
