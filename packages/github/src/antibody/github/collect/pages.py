import structlog

from antibody.github.collect.limits import MAXIMUM_PULL_REQUESTS_PER_COLLECTION
from antibody.github.collect.query import build_variables
from antibody.github.collect.schema import CollectionRequest, PullRequestNode, PullRequestsPage
from antibody.github.transport.schema import GraphQLTransport

logger = structlog.get_logger()


def log_page[NodeT: PullRequestNode](
    request: CollectionRequest[NodeT], page_number: int, pull_requests_collected: int
) -> None:
    """Log the progress of one collector after a page."""
    logger.info(
        "github.collect.page",
        collector=request.collector_name,
        page=page_number,
        pull_requests=pull_requests_collected,
    )


async def collect_pull_requests[NodeT: PullRequestNode](
    transport: GraphQLTransport, request: CollectionRequest[NodeT]
) -> tuple[NodeT, ...]:
    """Page through pull requests, newest update first, until one is older than `since`.

    Stops early once `MAXIMUM_PULL_REQUESTS_PER_COLLECTION` pull requests are collected, so a
    very active repository costs a bounded number of requests.

    Args:
        transport: The GraphQL transport.
        request: The repository, window, query and node model.

    Returns:
        Every pull request updated at or after `since`, parsed into the node model.
    """
    collected: list[NodeT] = []
    cursor: str | None = None
    page_number = 0

    while True:
        response = await transport.execute_graphql(request.query, build_variables(request, cursor))
        page = PullRequestsPage.model_validate(response).repository.pull_requests
        page_number += 1

        for raw_node in page.nodes:
            node = request.node_model.model_validate(raw_node)

            if node.updated_at < request.since:
                return tuple(collected)

            collected.append(node)

        log_page(request, page_number, len(collected))

        if len(collected) >= MAXIMUM_PULL_REQUESTS_PER_COLLECTION:
            return tuple(collected[:MAXIMUM_PULL_REQUESTS_PER_COLLECTION])

        if not page.page_info.has_next_page:
            return tuple(collected)

        cursor = page.page_info.end_cursor
