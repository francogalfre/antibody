from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.group.schema import Group, HarnessCoverage
from antibody.sources.cause.guess import guess_failure_cause


def build_finding(
    index: int,
    path: str | None,
    source: FindingSource = FindingSource.HUMAN,
    author: str = "maintainer-one",
) -> Finding:
    return Finding(
        id=f"f{index}",
        source=source,
        origin=FindingOrigin.REVIEW_THREAD,
        repository="acme/widgets",
        pull_request_number=index,
        author_login=author,
        body="Body.",
        path=path,
        line=None,
        url="https://github.com/acme/widgets/pull/1#r1",
        created_at=datetime(2026, 11, 12, tzinfo=UTC),
    )


def build_group(findings: tuple[Finding, ...], *coverage: HarnessCoverage) -> Group:
    return Group(
        id="group-a",
        fingerprint="a",
        label="a",
        findings=findings,
        pull_request_count=len(findings),
        harness_coverage=coverage,
    )


def build_coverage(path: str, *, is_enforced: bool = False) -> HarnessCoverage:
    return HarnessCoverage(path=path, similarity=0.8, is_enforced=is_enforced)


WEB_FINDINGS = (build_finding(1, "apps/web/a.tsx"), build_finding(2, "apps/web/b.tsx"))


def test_no_coverage_is_a_missing_convention() -> None:
    hint = guess_failure_cause(build_group(WEB_FINDINGS))

    assert hint.cause is FailureCause.MISSING_CONVENTION
    assert hint.group_id == "group-a"


def test_prose_coverage_that_keeps_failing_is_an_ignored_instruction() -> None:
    hint = guess_failure_cause(build_group(WEB_FINDINGS, build_coverage("AGENTS.md")))

    assert hint.cause is FailureCause.IGNORED_INSTRUCTION


def test_hidden_folder_instructions_apply_everywhere() -> None:
    hint = guess_failure_cause(build_group(WEB_FINDINGS, build_coverage(".claude/rules/web.md")))

    assert hint.cause is FailureCause.IGNORED_INSTRUCTION


def test_instruction_scoped_to_another_folder_is_misplaced() -> None:
    hint = guess_failure_cause(build_group(WEB_FINDINGS, build_coverage("apps/api/AGENTS.md")))

    assert hint.cause is FailureCause.MISPLACED_INSTRUCTION


def test_instruction_in_the_same_folder_is_ignored_not_misplaced() -> None:
    hint = guess_failure_cause(build_group(WEB_FINDINGS, build_coverage("apps/web/AGENTS.md")))

    assert hint.cause is FailureCause.IGNORED_INSTRUCTION


def test_findings_without_paths_cannot_be_misplaced() -> None:
    findings = (build_finding(1, None), build_finding(2, None))

    hint = guess_failure_cause(build_group(findings, build_coverage("apps/api/AGENTS.md")))

    assert hint.cause is FailureCause.IGNORED_INSTRUCTION


def test_only_enforced_coverage_is_undetermined() -> None:
    hint = guess_failure_cause(
        build_group(WEB_FINDINGS, build_coverage("ruff.toml", is_enforced=True))
    )

    assert hint.cause is FailureCause.UNDETERMINED


def test_recurring_lint_and_test_failures_are_missing_verification() -> None:
    findings = (
        build_finding(1, "src/a.py", FindingSource.CI, "lint"),
        build_finding(2, "src/b.py", FindingSource.CI, "pytest"),
    )

    hint = guess_failure_cause(build_group(findings, build_coverage("ruff.toml", is_enforced=True)))

    assert hint.cause is FailureCause.MISSING_VERIFICATION


def test_ci_failure_of_an_unrelated_job_is_not_missing_verification() -> None:
    findings = (build_finding(1, None, FindingSource.CI, "deploy"),)

    assert guess_failure_cause(build_group(findings)).cause is FailureCause.MISSING_CONVENTION
