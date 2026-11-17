from collections.abc import Callable
from datetime import datetime

from antibody.github.collect.pages import collect_pull_requests
from antibody.github.collect.schema import CollectionRequest, PullRequestNode
from antibody.github.transport.schema import GraphQLTransport


async def collect_within_window[NodeT: PullRequestNode](
    transport: GraphQLTransport,
    request: CollectionRequest[NodeT],
    narrow: Callable[[NodeT, datetime], NodeT],
    has_content: Callable[[NodeT], bool],
) -> tuple[NodeT, ...]:
    """Page through pull requests, narrow each to the window and drop the empty ones.

    Args:
        transport: The GraphQL transport.
        request: The repository, window, query and node model.
        narrow: Keeps only what falls inside the window on one pull request.
        has_content: Tells whether a narrowed pull request still has anything to report.

    Returns:
        The narrowed pull requests that still have content.
    """
    pull_requests = await collect_pull_requests(transport, request)

    narrowed = tuple(narrow(pull_request, request.since) for pull_request in pull_requests)

    return tuple(pull_request for pull_request in narrowed if has_content(pull_request))
