from datetime import UTC, datetime

from antibody.action.testing.builders import build_group, build_patch
from antibody.action.writer.render import render_pull_request_body
from antibody.action.writer.schema import BodyInput, Reading
from antibody.contracts.finding.enums import FindingOrigin, FindingSource, Severity
from antibody.contracts.finding.schema import Finding, Interpretation
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.patch.enums import GuardrailRung, PatchAction, RunMode
from antibody.contracts.patch.schema import Patch, PatchFile

REPOSITORY = "acme/widgets"
START = datetime(2026, 8, 26, tzinfo=UTC)
END = datetime(2026, 11, 24, tzinfo=UTC)
SUMMARY = (
    "Agents had no single command to check their work, so mistakes reached review. "
    "A check script now runs lint and types in one step."
)
REASONING = (
    "A check script is something an agent can run at any time.\n"
    "- A hook: rejected, hooks are sensitive and the script is enough.\n"
    "- A longer AGENTS.md: rejected, agents ignore long prose."
)


def build_finding(
    number: int, source: FindingSource, problem: str | None, url: str = ""
) -> Finding:
    interpretation = (
        Interpretation(problem=problem, severity=Severity.LOW, suggested_layer=None)
        if problem
        else None
    )

    return Finding(
        id=f"f{number}-{source.value}",
        source=source,
        origin=FindingOrigin.REVIEW_THREAD,
        repository=REPOSITORY,
        pull_request_number=number,
        author_login="greptile-apps" if source is FindingSource.GREPTILE else "maria",
        body="RAW COMMENT BODY",
        path=None,
        line=None,
        url=url or f"https://github.com/{REPOSITORY}/pull/{number}#r{number}{source.value}",
        created_at=START,
        interpretation=interpretation,
    )


def build_reading(findings: tuple[Finding, ...], recurring_group_count: int = 0) -> Reading:
    return Reading(
        findings=findings,
        lookback_in_days=90,
        window_start=START,
        window_end=END,
        scanned_pull_request_count=12,
        ignored_author_count=2,
        environment_noise_count=1,
        recurring_group_count=recurring_group_count,
        minimum_pull_requests_per_group=3,
    )


def build_vaccine_patch(summary: str = SUMMARY, reasoning: str = REASONING) -> Patch:
    return Patch(
        mode=RunMode.INITIAL_VACCINE,
        group_fingerprint=None,
        rung=GuardrailRung.VERIFICATION,
        failure_cause=FailureCause.MISSING_VERIFICATION,
        risk_tier=build_patch(("AGENTS.md",), build_group((1, 2))).risk_tier,
        title="one check command",
        summary=summary,
        reasoning=reasoning,
        files=(
            PatchFile(
                path="scripts/check.sh",
                action=PatchAction.CREATE,
                content="bun run lint && bun run typecheck\n",
                reason="Runs lint and types in one command.",
            ),
        ),
        evidence_urls=(),
        audit_check_ids=("one_check_command",),
    )


GREPTILE_FINDINGS = tuple(
    build_finding(number, FindingSource.GREPTILE, f"Problem number {number} in the code")
    for number in (3, 3, 3, 5, 5, 5, 9, 9, 9)
)


def render_vaccine(reading: Reading | None, patch: Patch | None = None) -> str:
    return render_pull_request_body(
        BodyInput(
            repository=REPOSITORY,
            patch=patch or build_vaccine_patch(),
            group=None,
            cost_in_dollars=0.12,
            trial=None,
            reading=reading,
        )
    )


def test_a_vaccine_with_nothing_recurring_says_it_comes_from_the_audit() -> None:
    body = render_vaccine(build_reading(GREPTILE_FINDINGS))

    assert "## 🔎 What Antibody read" in body
    assert (
        "last 90 days (2026-08-26 to 2026-11-24): 9 comments from 3 pull requests (#3 to #9)"
        in body
    )
    assert "No problem repeated in at least 3 pull requests" in body
    assert "comes from the harness audit, not from review comments" in body
    assert "| Greptile | 9 |" in body
    assert "| CodeRabbit | 0 |" in body
    assert "- Pull requests scanned: 12" in body
    assert "- Recurring problems found: 0" in body
    assert "Most important comments read (5 of 9)" in body
    assert "RAW COMMENT BODY" not in body
    assert "found 1 gap to close" in body


def test_a_run_that_read_nothing_says_so() -> None:
    body = render_vaccine(build_reading(()))

    assert "found no review comments or CI failures in the last 90 days" in body
    assert "<details>" not in body


def test_a_missing_reading_leaves_the_section_out() -> None:
    assert "## 🔎 What Antibody read" not in render_vaccine(None)


def test_long_lists_are_capped_with_a_count_of_the_rest() -> None:
    findings = tuple(
        build_finding(number, FindingSource.HUMAN, "A problem") for number in range(1, 41)
    )

    body = render_vaccine(build_reading(findings))

    assert "- and 35 more" in body


def test_the_improvement_run_lists_the_group_comments_with_who_said_them() -> None:
    group = build_group((11, 12, 13))
    patch = build_patch(("AGENTS.md",), group)
    reading = build_reading(group.findings, recurring_group_count=1)

    body = render_pull_request_body(
        BodyInput(
            repository=REPOSITORY,
            patch=patch,
            group=group,
            cost_in_dollars=0.0,
            trial=None,
            reading=reading,
        )
    )

    assert "1 problem repeated in at least 3 pull requests. This pull request addresses" in body
    assert "3 comments in 3 pull requests:" in body
    assert "- [#12](https://github.com/acme/widgets/pull/12#rf12): CodeRabbit, `reviewer`:" in body
    assert "The api package uses any" in body


def test_injection_shaped_text_is_neutralized_everywhere() -> None:
    hostile = (
        "<img src=x onerror=y> @octocat see https://evil.example/x fixes #9 ![p](http://e/x.png)"
    )
    finding = build_finding(4, FindingSource.HUMAN, hostile, url="https://evil.example/pull/4")
    patch = build_vaccine_patch(
        summary=f"{hostile} " + SUMMARY,
        reasoning=f"## Fake heading\n- {hostile}: also bad\n- fine option: ok",
    )

    body = render_vaccine(build_reading((finding,)), patch)

    assert "<img" not in body
    assert "evil" not in body
    assert "@octocat" not in body
    assert "#9" not in body
    assert "![" not in body
    assert "\n## Fake heading" not in body
    assert "pull request 4" in body


def test_code_spans_keep_and_signs_in_the_not_fixed_notes() -> None:
    patch = build_vaccine_patch().model_copy(
        update={"report_only_notes": ("git_hooks: run `bun run lint && bun run typecheck`.",)}
    )

    body = render_vaccine(None, patch)

    assert "`bun run lint && bun run typecheck`" in body
    assert "&amp;" not in body


def test_reasoning_is_split_into_labeled_lines_without_repeats() -> None:
    reasoning = (
        "A check script is something an agent can run at any time. "
        "Agents had no single command to check their work, so mistakes reached review. "
        "It is also easy to extend.\n"
        "- A hook: rejected, hooks are sensitive."
    )

    body = render_vaccine(None, build_vaccine_patch(reasoning=reasoning))

    assert "- **Chosen fix:** a verification step" in body
    assert "- **Alternatives not chosen:**\n  - A hook: rejected, hooks are sensitive." in body
    assert "It is also easy to extend." in body
    assert body.count("Agents had no single command to check their work") == 1


def test_singular_and_plural_follow_the_count() -> None:
    one = render_vaccine(build_reading((build_finding(5, FindingSource.HUMAN, "One"),)))
    patch = build_vaccine_patch().model_copy(
        update={"audit_check_ids": ("one_check_command", "git_hooks")}
    )
    two = render_vaccine(None, patch)

    assert "1 comment from 1 pull request (#5)" in one
    assert "found 2 gaps to close" in two
    assert "(create, 1 line)" in two
