import json
from datetime import UTC, datetime
from pathlib import Path

from antibody.github.collect.reviews import collect_reviews
from antibody.github.testing.fake import FakeGraphQLTransport
from antibody.github.transport.schema import JsonObject

SINCE = datetime(2026, 11, 5, tzinfo=UTC)


def load_page() -> JsonObject:
    return json.loads(Path(__file__).with_name("reviews.json").read_text())


async def test_only_submitted_reviews_inside_the_window_are_kept() -> None:
    transport = FakeGraphQLTransport([load_page()])

    pull_requests = await collect_reviews(transport, "acme/widgets", SINCE)

    review_ids = [review.id for review in pull_requests[0].reviews.nodes]
    assert review_ids == ["PRR_1"]


async def test_single_page_makes_a_single_request() -> None:
    transport = FakeGraphQLTransport([load_page()])

    await collect_reviews(transport, "acme/widgets", SINCE)

    assert len(transport.variables_sent) == 1
