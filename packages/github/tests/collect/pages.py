from datetime import UTC, datetime

from antibody.github.collect.limits import MAXIMUM_PULL_REQUESTS_PER_COLLECTION
from antibody.github.collect.pages import collect_pull_requests
from antibody.github.collect.query import build_query
from antibody.github.collect.schema import CollectionRequest, PullRequestNode
from antibody.github.pagination.limits import PULL_REQUESTS_PER_PAGE
from antibody.github.testing.fake import FakeGraphQLTransport
from antibody.github.transport.schema import JsonObject

SINCE = datetime(2026, 1, 1, tzinfo=UTC)


def build_page(first_number: int, *, has_next_page: bool) -> JsonObject:
    nodes: list[JsonObject] = [
        {
            "number": first_number + offset,
            "url": f"https://github.com/acme/widgets/pull/{first_number + offset}",
            "updatedAt": "2026-11-12T10:00:00Z",
        }
        for offset in range(PULL_REQUESTS_PER_PAGE)
    ]

    return {
        "repository": {
            "pullRequests": {
                "pageInfo": {"hasNextPage": has_next_page, "endCursor": f"cursor-{first_number}"},
                "nodes": list(nodes),
            }
        }
    }


def build_request() -> CollectionRequest[PullRequestNode]:
    return CollectionRequest[PullRequestNode](
        collector_name="test",
        repository="acme/widgets",
        since=SINCE,
        query=build_query("number"),
        node_model=PullRequestNode,
    )


async def test_collection_stops_at_the_pull_request_cap_without_reading_more_pages() -> None:
    pages_needed = -(-MAXIMUM_PULL_REQUESTS_PER_COLLECTION // PULL_REQUESTS_PER_PAGE)
    pages = [
        build_page(index * PULL_REQUESTS_PER_PAGE, has_next_page=True)
        for index in range(pages_needed + 5)
    ]
    transport = FakeGraphQLTransport(pages)

    collected = await collect_pull_requests(transport, build_request())

    assert len(collected) == MAXIMUM_PULL_REQUESTS_PER_COLLECTION
    assert len(transport.variables_sent) == pages_needed


async def test_a_small_repository_is_read_to_the_last_page() -> None:
    transport = FakeGraphQLTransport(
        [build_page(0, has_next_page=True), build_page(100, has_next_page=False)]
    )

    collected = await collect_pull_requests(transport, build_request())

    assert len(collected) == 2 * PULL_REQUESTS_PER_PAGE
    assert len(transport.variables_sent) == 2
