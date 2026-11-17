from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.sources.grouping.rank import rank_groups_by_recurrence


def build_group(fingerprint: str, pull_request_count: int, finding_count: int) -> Group:
    finding = Finding(
        id="f",
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=1,
        author_login="maintainer-one",
        body="Body.",
        path=None,
        line=None,
        url="https://github.com/acme/widgets/pull/1#r1",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )

    return Group(
        id=f"group-{fingerprint}",
        fingerprint=fingerprint,
        label=fingerprint,
        findings=(finding,) * finding_count,
        pull_request_count=pull_request_count,
    )


def test_groups_are_ordered_by_pull_requests_then_findings_then_fingerprint() -> None:
    groups = (
        build_group("c", pull_request_count=2, finding_count=5),
        build_group("b", pull_request_count=3, finding_count=3),
        build_group("a", pull_request_count=3, finding_count=3),
        build_group("d", pull_request_count=3, finding_count=4),
    )

    ranked = rank_groups_by_recurrence(groups)

    assert [group.fingerprint for group in ranked] == ["d", "a", "b", "c"]
