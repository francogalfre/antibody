from datetime import UTC, datetime, timedelta

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.grouping.recent import keep_most_recent_findings

START = datetime(2026, 11, 1, tzinfo=UTC)


def build_finding(day_offset: int) -> Finding:
    return Finding(
        id=f"finding-{day_offset}",
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=day_offset + 1,
        author_login="maintainer-one",
        body="Use structured logging.",
        path=None,
        line=None,
        url=f"https://github.com/acme/widgets/pull/{day_offset + 1}",
        created_at=START + timedelta(days=day_offset),
    )


def test_findings_under_the_cap_are_returned_untouched() -> None:
    findings = [build_finding(2), build_finding(0), build_finding(1)]

    assert keep_most_recent_findings(findings, 3) == findings


def test_findings_over_the_cap_keep_the_most_recent_ones() -> None:
    findings = [build_finding(offset) for offset in (3, 0, 4, 1, 2)]

    kept = keep_most_recent_findings(findings, 2)

    assert [finding.id for finding in kept] == ["finding-4", "finding-3"]
