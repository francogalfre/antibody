from datetime import datetime

from antibody.github.collect.pages import collect_pull_requests
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import CollectionRequest, PullRequestNode
from antibody.github.transport.schema import GraphQLTransport

NO_SELECTION = ""
COUNT_QUERY = build_query(NO_SELECTION)


async def count_pull_requests(transport: GraphQLTransport, repository: str, since: datetime) -> int:
    """Count the pull requests updated at or after a moment.

    Args:
        transport: The GraphQL transport.
        repository: The repository as `owner/name`.
        since: The start of the collection window.

    Returns:
        How many pull requests a collector reads for the window.
    """
    request = CollectionRequest[PullRequestNode](
        repository=repository,
        since=since,
        query=COUNT_QUERY,
        node_model=PullRequestNode,
        collector_name="count",
    )

    return len(await collect_pull_requests(transport, request))
