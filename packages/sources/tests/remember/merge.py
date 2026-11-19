from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource, Severity
from antibody.contracts.finding.schema import Finding, Interpretation
from antibody.contracts.state.schema import RememberedFinding
from antibody.sources.remember.convert import remember_findings
from antibody.sources.remember.merge import merge_remembered_findings
from antibody.sources.remember.schema import MergeRequest

NOW = datetime(2026, 11, 18, tzinfo=UTC)


def build_finding(finding_id: str, problem: str | None) -> Finding:
    interpretation = (
        Interpretation(problem=problem, severity=Severity.HIGH, suggested_layer=None)
        if problem
        else None
    )

    return Finding(
        id=finding_id,
        source=FindingSource.CODERABBIT,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=4,
        author_login="review-bot",
        body="Verbatim comment text that must never be stored.",
        path="src/cart.py",
        line=10,
        url="https://github.com/acme/widgets/pull/4#r1",
        created_at=datetime(2026, 11, 10, tzinfo=UTC),
        interpretation=interpretation,
    )


def build_remembered(finding_id: str, created_day: int, created_month: int) -> RememberedFinding:
    return RememberedFinding(
        id=finding_id,
        source=FindingSource.HUMAN,
        pull_request_number=2,
        url="https://github.com/acme/widgets/pull/2#r1",
        problem="Missing guard for empty carts.",
        severity=Severity.LOW,
        created_at=datetime(2026, created_month, created_day, tzinfo=UTC),
    )


def build_request(
    remembered: tuple[RememberedFinding, ...], findings: tuple[Finding, ...] = ()
) -> MergeRequest:
    return MergeRequest(
        findings=findings,
        remembered_findings=remembered,
        repository="acme/widgets",
        lookback_in_days=30,
        now=NOW,
    )


def test_only_interpreted_findings_are_remembered_without_the_body() -> None:
    findings = (build_finding("a", "Missing guard."), build_finding("b", None))

    remembered = remember_findings(findings)

    assert [item.id for item in remembered] == ["a"]
    assert remembered[0].problem == "Missing guard."
    assert "Verbatim" not in remembered[0].model_dump_json()


def test_remembered_findings_inside_the_window_join_the_new_ones() -> None:
    request = build_request((build_remembered("old", 20, 9), build_remembered("recent", 5, 11)))

    merged = merge_remembered_findings(request)

    assert [finding.id for finding in merged] == ["recent"]
    assert merged[0].body == "Missing guard for empty carts."
    assert merged[0].interpretation is not None
    assert merged[0].interpretation.severity == Severity.LOW


def test_remembered_findings_already_collected_are_not_duplicated() -> None:
    request = build_request(
        (build_remembered("a", 5, 11),), findings=(build_finding("a", "Missing guard."),)
    )

    merged = merge_remembered_findings(request)

    assert [finding.id for finding in merged] == ["a"]
    assert merged[0].body.startswith("Verbatim")
