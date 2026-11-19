from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.contracts.state.schema import TrackedRule
from antibody.sources.measure.count import count_findings_after_merge

PROPOSED_AT = datetime(2026, 10, 1, tzinfo=UTC)

MERGED_AT = datetime(2026, 10, 10, tzinfo=UTC)


def build_finding(day: int) -> Finding:
    return Finding(
        id=f"finding-{day}",
        source=FindingSource.HUMAN,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=day,
        author_login="maintainer-one",
        body="Body.",
        path=None,
        line=None,
        url=f"https://github.com/acme/widgets/pull/{day}#r1",
        created_at=datetime(2026, 10, day, tzinfo=UTC),
    )


def build_group(fingerprint: str, finding_days: tuple[int, ...]) -> Group:
    findings = tuple(build_finding(day) for day in finding_days)

    return Group(
        id=fingerprint,
        fingerprint=fingerprint,
        label="Label",
        findings=findings,
        pull_request_count=len(findings),
    )


def build_rule(finding_ids: tuple[str, ...], merged_at: datetime | None) -> TrackedRule:
    return TrackedRule(
        path=".agents/rules/cart.md",
        group_fingerprint="fingerprint-before",
        created_at=PROPOSED_AT,
        findings_before_count=2,
        findings_after_count=None,
        merged_at=merged_at,
        finding_ids=finding_ids,
    )


def test_group_with_a_new_fingerprint_still_counts_when_it_shares_a_finding() -> None:
    rule = build_rule(("finding-2",), merged_at=None)
    grown_group = build_group("fingerprint-after", (2, 20, 21))

    assert count_findings_after_merge(rule, (grown_group,)) == 3


def test_unrelated_group_is_not_counted() -> None:
    rule = build_rule(("finding-2",), merged_at=None)
    other_group = build_group("fingerprint-other", (20, 21))

    assert count_findings_after_merge(rule, (other_group,)) == 0


def test_merge_date_wins_over_the_proposal_date() -> None:
    rule = build_rule(("finding-2",), merged_at=MERGED_AT)
    grown_group = build_group("fingerprint-after", (2, 5, 20))

    assert count_findings_after_merge(rule, (grown_group,)) == 1
