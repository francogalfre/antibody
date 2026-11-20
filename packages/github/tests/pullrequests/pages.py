from datetime import UTC, datetime

from antibody.github.pullrequests.enums import PullRequestState
from antibody.github.pullrequests.limits import PAGE_SIZE_IN_PULL_REQUESTS
from antibody.github.pullrequests.pages import collect_pull_request_pages
from antibody.github.pullrequests.schema import PullRequestSummary
from antibody.github.testing.fake import FakePullRequestTransport


def build_full_page(updated_at: datetime) -> tuple[PullRequestSummary, ...]:
    return tuple(
        PullRequestSummary(
            number=number,
            title="Antibody: rule",
            url="https://github.com/acme/widgets/pull/1",
            head_branch="antibody/rule",
            head_repository="acme/widgets",
            base_repository="acme/widgets",
            author_login="github-actions[bot]",
            label_names=(),
            created_at=updated_at,
            updated_at=updated_at,
            closed_at=updated_at,
            merged_at=None,
        )
        for number in range(PAGE_SIZE_IN_PULL_REQUESTS)
    )


async def test_paging_stops_at_the_first_page_older_than_the_window() -> None:
    old_page = build_full_page(datetime(2026, 1, 1, tzinfo=UTC))
    transport = FakePullRequestTransport({PullRequestState.CLOSED: [old_page, old_page]})

    await collect_pull_request_pages(
        transport, "acme/widgets", PullRequestState.CLOSED, datetime(2026, 11, 1, tzinfo=UTC)
    )

    assert transport.operations == ["read_pull_request_page:closed:1"]


async def test_paging_continues_while_pages_are_inside_the_window() -> None:
    recent_page = build_full_page(datetime(2026, 11, 10, tzinfo=UTC))
    transport = FakePullRequestTransport({PullRequestState.CLOSED: [recent_page, ()]})

    pull_requests = await collect_pull_request_pages(
        transport, "acme/widgets", PullRequestState.CLOSED, datetime(2026, 11, 1, tzinfo=UTC)
    )

    assert len(pull_requests) == PAGE_SIZE_IN_PULL_REQUESTS
    assert len(transport.operations) == 2
