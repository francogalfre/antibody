from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.sources.grouping.select import select_groups_for_engineer


def build_group(fingerprint: str, pull_request_count: int, newest_day: int) -> Group:
    finding = Finding(
        id=fingerprint,
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=1,
        author_login="maintainer-one",
        body="Body.",
        path=None,
        line=None,
        url="https://github.com/acme/widgets/pull/1#r1",
        created_at=datetime(2026, 11, newest_day, tzinfo=UTC),
    )

    return Group(
        id=f"group-{fingerprint}",
        fingerprint=fingerprint,
        label=fingerprint,
        findings=(finding,),
        pull_request_count=pull_request_count,
    )


def test_recency_breaks_ties_between_equally_recurring_groups() -> None:
    groups = (build_group("old", 3, 2), build_group("new", 3, 20))

    selected = select_groups_for_engineer(groups, frozenset(), groups_per_run=2)

    assert [group.fingerprint for group in selected] == ["new", "old"]


def test_groups_seen_unchanged_are_excluded() -> None:
    groups = (build_group("a", 5, 10), build_group("b", 4, 10), build_group("c", 3, 10))

    selected = select_groups_for_engineer(groups, frozenset({"a"}), groups_per_run=3)

    assert [group.fingerprint for group in selected] == ["b", "c"]


def test_only_the_top_groups_per_run_are_selected() -> None:
    groups = (build_group("a", 5, 10), build_group("b", 4, 10), build_group("c", 3, 10))

    selected = select_groups_for_engineer(groups, frozenset(), groups_per_run=2)

    assert [group.fingerprint for group in selected] == ["a", "b"]
