import json
from datetime import UTC, datetime
from pathlib import Path

from antibody.github.collect.authorship import collect_pull_request_authorship
from antibody.github.collect.limits import MAXIMUM_COMMIT_MESSAGE_LENGTH_IN_CHARACTERS
from antibody.github.testing.fake import FakeGraphQLTransport
from antibody.github.transport.schema import JsonObject

SINCE = datetime(2026, 11, 5, tzinfo=UTC)


def load_page(name: str) -> JsonObject:
    return json.loads(Path(__file__).with_name(name).read_text())


def build_transport() -> FakeGraphQLTransport:
    return FakeGraphQLTransport(
        [load_page("authorship_first.json"), load_page("authorship_second.json")]
    )


async def test_pagination_follows_cursor_and_stops_at_old_pull_request() -> None:
    transport = build_transport()

    authorships = await collect_pull_request_authorship(transport, "acme/widgets", SINCE)

    assert [authorship.pull_request_number for authorship in authorships] == [12, 11]
    assert transport.variables_sent[1]["cursor"] == "cursor-one"


async def test_author_login_and_commit_messages_are_returned() -> None:
    transport = build_transport()

    authorships = await collect_pull_request_authorship(transport, "acme/widgets", SINCE)

    assert authorships[0].author_login == "claude-code-bot"
    assert "Co-Authored-By: Claude" in authorships[0].commit_messages[0]


async def test_deleted_author_is_none() -> None:
    transport = build_transport()

    authorships = await collect_pull_request_authorship(transport, "acme/widgets", SINCE)

    assert authorships[1].author_login is None


async def test_long_commit_message_is_truncated() -> None:
    transport = build_transport()

    authorships = await collect_pull_request_authorship(transport, "acme/widgets", SINCE)

    message = authorships[0].commit_messages[1]
    assert len(message) == MAXIMUM_COMMIT_MESSAGE_LENGTH_IN_CHARACTERS


async def test_query_caps_commits_per_pull_request() -> None:
    transport = build_transport()

    await collect_pull_request_authorship(transport, "acme/widgets", SINCE)

    assert "commits(last: 50)" in transport.queries_sent[0]
