import json
from datetime import UTC, datetime
from pathlib import Path

from antibody.github.collect.threads import collect_review_threads
from antibody.github.testing.fake import FakeGraphQLTransport
from antibody.github.transport.schema import JsonObject

SINCE = datetime(2026, 11, 5, tzinfo=UTC)


def load_page(name: str) -> JsonObject:
    return json.loads(Path(__file__).with_name(name).read_text())


async def test_pagination_follows_cursor_and_stops_at_old_pull_request() -> None:
    transport = FakeGraphQLTransport([load_page("first.json"), load_page("second.json")])

    pull_requests = await collect_review_threads(transport, "acme/widgets", SINCE)

    assert [pull_request.number for pull_request in pull_requests] == [12, 9]
    assert transport.variables_sent[0]["cursor"] is None
    assert transport.variables_sent[1]["cursor"] == "cursor-one"
    assert transport.variables_sent[1]["owner"] == "acme"


async def test_threads_without_comments_inside_the_window_are_dropped() -> None:
    transport = FakeGraphQLTransport([load_page("first.json"), load_page("second.json")])

    pull_requests = await collect_review_threads(transport, "acme/widgets", SINCE)

    thread_ids = [thread.id for thread in pull_requests[0].review_threads.nodes]
    assert thread_ids == ["PRRT_new"]


async def test_comment_author_type_and_association_are_kept() -> None:
    transport = FakeGraphQLTransport([load_page("first.json"), load_page("second.json")])

    pull_requests = await collect_review_threads(transport, "acme/widgets", SINCE)

    first_comment = pull_requests[0].review_threads.nodes[0].comments.nodes[0]
    assert first_comment.author is not None
    assert first_comment.author.type_name == "Bot"
    assert first_comment.author_association == "NONE"


async def test_diff_hunk_of_the_comment_is_kept() -> None:
    transport = FakeGraphQLTransport([load_page("first.json"), load_page("second.json")])

    pull_requests = await collect_review_threads(transport, "acme/widgets", SINCE)

    first_comment = pull_requests[0].review_threads.nodes[0].comments.nodes[0]
    assert first_comment.diff_hunk == "@@ -1,3 +1,4 @@\n+average = total / len(items)"
