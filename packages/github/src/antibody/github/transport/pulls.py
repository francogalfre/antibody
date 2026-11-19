from githubkit import GitHub, TokenAuthStrategy
from githubkit.exception import GitHubException, RequestFailed
from githubkit_schemas.latest.models import PullRequestSimple

from antibody.github.labels.schema import LabelAttachment, LabelCreation
from antibody.github.pullrequests.limits import PAGE_SIZE_IN_PULL_REQUESTS
from antibody.github.pullrequests.schema import PullRequestPageRequest, PullRequestSummary
from antibody.github.transport.limits import NOT_FOUND_STATUS_CODE
from antibody.github.transport.repository import split_repository
from antibody.github.transport.translate import translate_failure


def summarize_pull_request(pull_request: PullRequestSimple) -> PullRequestSummary:
    """Turn a githubkit pull request into a summary.

    Args:
        pull_request: The githubkit model.

    Returns:
        The summary with label names and dates.
    """
    return PullRequestSummary(
        number=pull_request.number,
        title=pull_request.title,
        url=pull_request.html_url,
        head_branch=pull_request.head.ref,
        head_repository=None
        if pull_request.head.repo is None
        else pull_request.head.repo.full_name,
        base_repository=pull_request.base.repo.full_name,
        author_login=None if pull_request.user is None else pull_request.user.login,
        label_names=tuple(label.name for label in pull_request.labels),
        created_at=pull_request.created_at,
        updated_at=pull_request.updated_at,
        closed_at=pull_request.closed_at,
        merged_at=pull_request.merged_at,
    )


class GitHubKitPullRequestTransport:
    def __init__(self, client: GitHub[TokenAuthStrategy]) -> None:
        self._client = client

    async def read_pull_request_page(
        self, request: PullRequestPageRequest
    ) -> tuple[PullRequestSummary, ...]:
        """Read one page of pull requests, most recently updated first."""
        owner, name = split_repository(request.repository)

        try:
            response = await self._client.rest.pulls.async_list(
                owner,
                name,
                state=request.state.value,
                sort="updated",
                direction="desc",
                per_page=PAGE_SIZE_IN_PULL_REQUESTS,
                page=request.page_number,
            )

        except GitHubException as error:
            raise translate_failure(error) from error

        return tuple(summarize_pull_request(pull) for pull in response.parsed_data)

    async def has_label(self, repository: str, label_name: str) -> bool:
        """Tell whether the repository already has a label."""
        owner, name = split_repository(repository)

        try:
            await self._client.rest.issues.async_get_label(owner, name, label_name)

        except RequestFailed as error:
            if error.response.status_code == NOT_FOUND_STATUS_CODE:
                return False

            raise translate_failure(error) from error

        return True

    async def create_label(self, request: LabelCreation) -> None:
        """Create a label in the repository."""
        owner, name = split_repository(request.repository)

        try:
            await self._client.rest.issues.async_create_label(
                owner, name, name=request.name, color=request.color, description=request.description
            )

        except GitHubException as error:
            raise translate_failure(error) from error

    async def attach_label(self, request: LabelAttachment) -> None:
        """Add an existing label to a pull request."""
        owner, name = split_repository(request.repository)

        try:
            await self._client.rest.issues.async_add_labels(
                owner, name, request.pull_request_number, data=[request.label_name]
            )

        except GitHubException as error:
            raise translate_failure(error) from error
