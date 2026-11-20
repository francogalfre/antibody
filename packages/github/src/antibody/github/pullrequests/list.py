from datetime import datetime

from antibody.github.pullrequests.enums import PullRequestState
from antibody.github.pullrequests.identify import is_antibody_pull_request
from antibody.github.pullrequests.pages import collect_pull_request_pages
from antibody.github.pullrequests.schema import PullRequestSummary
from antibody.github.transport.schema import PullRequestTransport


async def list_open_antibody_pull_requests(
    transport: PullRequestTransport, repository: str
) -> tuple[PullRequestSummary, ...]:
    """List the open pull requests Antibody opened.

    Args:
        transport: The pull request transport.
        repository: The repository as `owner/name`.

    Returns:
        The open pull requests with the Antibody branch prefix or label.
    """
    pull_requests = await collect_pull_request_pages(
        transport, repository, PullRequestState.OPEN, None
    )

    return tuple(pull for pull in pull_requests if is_antibody_pull_request(pull))


async def list_rejected_antibody_pull_requests(
    transport: PullRequestTransport, repository: str, since: datetime
) -> tuple[PullRequestSummary, ...]:
    """List Antibody pull requests closed without a merge since a moment.

    Args:
        transport: The pull request transport.
        repository: The repository as `owner/name`.
        since: The start of the window.

    Returns:
        The rejected pull requests, most recently updated first.
    """
    pull_requests = await collect_pull_request_pages(
        transport, repository, PullRequestState.CLOSED, since
    )

    return tuple(
        pull
        for pull in pull_requests
        if is_antibody_pull_request(pull)
        and pull.merged_at is None
        and pull.closed_at is not None
        and pull.closed_at >= since
    )


async def list_merged_antibody_pull_requests(
    transport: PullRequestTransport, repository: str, since: datetime
) -> tuple[PullRequestSummary, ...]:
    """List Antibody pull requests merged since a moment, with their merge date.

    Args:
        transport: The pull request transport.
        repository: The repository as `owner/name`.
        since: The start of the window.

    Returns:
        The merged pull requests, each carrying `merged_at`.
    """
    pull_requests = await collect_pull_request_pages(
        transport, repository, PullRequestState.CLOSED, since
    )

    return tuple(
        pull
        for pull in pull_requests
        if is_antibody_pull_request(pull) and pull.merged_at is not None and pull.merged_at >= since
    )
