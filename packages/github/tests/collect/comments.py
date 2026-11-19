import json
from datetime import UTC, datetime
from pathlib import Path

from antibody.github.collect.comments import collect_issue_comments
from antibody.github.testing.fake import FakeGraphQLTransport
from antibody.github.transport.schema import JsonObject

SINCE = datetime(2026, 11, 5, tzinfo=UTC)


def load_page() -> JsonObject:
    return json.loads(Path(__file__).with_name("comments.json").read_text())


async def test_old_comments_and_empty_pull_requests_are_dropped() -> None:
    transport = FakeGraphQLTransport([load_page()])

    pull_requests = await collect_issue_comments(transport, "acme/widgets", SINCE)

    assert [pull_request.number for pull_request in pull_requests] == [12]
    assert [comment.id for comment in pull_requests[0].comments.nodes] == ["IC_1"]
