from antibody.github.collect.documents import PULL_REQUESTS_QUERY_TEMPLATE, SELECTION_PLACEHOLDER
from antibody.github.collect.schema import CollectionRequest, PullRequestNode
from antibody.github.pagination.limits import PULL_REQUESTS_PER_PAGE
from antibody.github.transport.repository import split_repository
from antibody.github.transport.schema import JsonObject


def build_query(selection: str) -> str:
    """Insert a selection into the shared pull request query.

    Args:
        selection: The fields to read on every pull request.

    Returns:
        The complete GraphQL document.
    """
    return PULL_REQUESTS_QUERY_TEMPLATE.replace(SELECTION_PLACEHOLDER, selection)


def build_variables[NodeT: PullRequestNode](
    request: CollectionRequest[NodeT], cursor: str | None
) -> JsonObject:
    """Build the variables of one page request.

    Args:
        request: The collection request.
        cursor: The end cursor of the previous page, or None for the first page.

    Returns:
        The GraphQL variables.
    """
    owner, name = split_repository(request.repository)
    return {"owner": owner, "name": name, "cursor": cursor, "pageSize": PULL_REQUESTS_PER_PAGE}
