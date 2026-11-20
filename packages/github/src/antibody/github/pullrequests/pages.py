from datetime import datetime

from antibody.github.pullrequests.enums import PullRequestState
from antibody.github.pullrequests.limits import MAXIMUM_PAGE_COUNT, PAGE_SIZE_IN_PULL_REQUESTS
from antibody.github.pullrequests.schema import PullRequestPageRequest, PullRequestSummary
from antibody.github.transport.schema import PullRequestTransport


def is_page_older_than(page: tuple[PullRequestSummary, ...], since: datetime) -> bool:
    """Tell whether every pull request on a page was last updated before a moment.

    Args:
        page: One page, most recently updated first.
        since: The moment.

    Returns:
        True when nothing on the page can fall inside the window.
    """
    return all(pull_request.updated_at < since for pull_request in page)


async def collect_pull_request_pages(
    transport: PullRequestTransport,
    repository: str,
    state: PullRequestState,
    since: datetime | None,
) -> tuple[PullRequestSummary, ...]:
    """Read pull requests page by page until the window or the page cap ends.

    Args:
        transport: The pull request transport.
        repository: The repository as `owner/name`.
        state: Open or closed pull requests.
        since: When set, stop at the first page that is entirely older.

    Returns:
        The pull requests read, most recently updated first.
    """
    collected: list[PullRequestSummary] = []

    for page_number in range(1, MAXIMUM_PAGE_COUNT + 1):
        request = PullRequestPageRequest(
            repository=repository, state=state, page_number=page_number
        )
        page = await transport.read_pull_request_page(request)

        collected.extend(page)

        if len(page) < PAGE_SIZE_IN_PULL_REQUESTS:
            break

        if since is not None and is_page_older_than(page, since):
            break

    return tuple(collected)
