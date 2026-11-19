from antibody.github.collect.query import build_variables
from antibody.github.collect.schema import CollectionRequest, PullRequestNode, PullRequestsPage
from antibody.github.transport.schema import GraphQLTransport


async def collect_pull_requests[NodeT: PullRequestNode](
    transport: GraphQLTransport, request: CollectionRequest[NodeT]
) -> tuple[NodeT, ...]:
    """Page through pull requests, newest update first, until one is older than `since`.

    Args:
        transport: The GraphQL transport.
        request: The repository, window, query and node model.

    Returns:
        Every pull request updated at or after `since`, parsed into the node model.
    """
    collected: list[NodeT] = []
    cursor: str | None = None

    while True:
        response = await transport.execute_graphql(request.query, build_variables(request, cursor))
        page = PullRequestsPage.model_validate(response).repository.pull_requests

        for raw_node in page.nodes:
            node = request.node_model.model_validate(raw_node)

            if node.updated_at < request.since:
                return tuple(collected)

            collected.append(node)

        if not page.page_info.has_next_page:
            return tuple(collected)

        cursor = page.page_info.end_cursor
