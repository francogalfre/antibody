from datetime import UTC, datetime

from antibody.github.pullrequests.enums import PullRequestState
from antibody.github.pullrequests.list import (
    list_merged_antibody_pull_requests,
    list_open_antibody_pull_requests,
    list_rejected_antibody_pull_requests,
)
from antibody.github.pullrequests.schema import PullRequestSummary
from antibody.github.testing.fake import FakePullRequestTransport

SINCE = datetime(2026, 11, 1, tzinfo=UTC)


def build_pull_request(
    number: int,
    *,
    closed_day: int | None = None,
    is_merged: bool = False,
) -> PullRequestSummary:
    closed_at = datetime(2026, 11, closed_day, tzinfo=UTC) if closed_day else None

    return PullRequestSummary(
        number=number,
        title=f"Antibody: rule {number}",
        url=f"https://github.com/acme/widgets/pull/{number}",
        head_branch="antibody/rule",
        head_repository="acme/widgets",
        base_repository="acme/widgets",
        author_login="github-actions[bot]",
        label_names=(),
        created_at=datetime(2026, 10, 1, tzinfo=UTC),
        updated_at=closed_at or datetime(2026, 11, 10, tzinfo=UTC),
        closed_at=closed_at,
        merged_at=closed_at if is_merged else None,
    )


async def test_open_listing_keeps_only_same_repository_bot_pull_requests_with_the_prefix() -> None:
    page = (
        build_pull_request(1),
        build_pull_request(2).model_copy(update={"author_login": "antibody-app[bot]"}),
        build_pull_request(3).model_copy(
            update={"head_branch": "feature/cart", "label_names": ("antibody",)}
        ),
        build_pull_request(4).model_copy(update={"head_repository": "stranger/widgets"}),
        build_pull_request(5).model_copy(update={"head_repository": None}),
        build_pull_request(6).model_copy(update={"author_login": "stranger"}),
        build_pull_request(7).model_copy(update={"author_login": None}),
        build_pull_request(8).model_copy(update={"head_repository": "ACME/Widgets"}),
    )
    transport = FakePullRequestTransport({PullRequestState.OPEN: [page]})

    pull_requests = await list_open_antibody_pull_requests(transport, "acme/widgets")

    assert [pull.number for pull in pull_requests] == [1, 2, 8]


async def test_a_fork_pull_request_never_counts_even_with_prefix_and_bot_author() -> None:
    page = (
        build_pull_request(1, closed_day=10).model_copy(update={"head_repository": "fork/widgets"}),
    )
    transport = FakePullRequestTransport({PullRequestState.CLOSED: [page, page]})

    rejected = await list_rejected_antibody_pull_requests(transport, "acme/widgets", SINCE)

    assert rejected == ()


async def test_rejected_listing_excludes_merged_and_foreign_ones() -> None:
    page = (
        build_pull_request(1, closed_day=10),
        build_pull_request(2, closed_day=11, is_merged=True),
        build_pull_request(4, closed_day=12).model_copy(update={"head_branch": "feature/cart"}),
    )
    transport = FakePullRequestTransport({PullRequestState.CLOSED: [page]})

    pull_requests = await list_rejected_antibody_pull_requests(transport, "acme/widgets", SINCE)

    assert [pull.number for pull in pull_requests] == [1]


async def test_merged_listing_carries_the_merge_date() -> None:
    page = (
        build_pull_request(1, closed_day=10),
        build_pull_request(2, closed_day=11, is_merged=True),
    )
    transport = FakePullRequestTransport({PullRequestState.CLOSED: [page]})

    pull_requests = await list_merged_antibody_pull_requests(transport, "acme/widgets", SINCE)

    assert [pull.number for pull in pull_requests] == [2]
    assert pull_requests[0].merged_at == datetime(2026, 11, 11, tzinfo=UTC)
