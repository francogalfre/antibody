from antibody.action.testing.builders import COMMENT_BODY, build_group
from antibody.action.writer.render import build_pull_request_title, render_pull_request_body
from antibody.action.writer.schema import BodyInput
from antibody.contracts.audit.schema import AuditCheck, HarnessAudit
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.harness.enums import HarnessLayer, RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction, RunMode
from antibody.contracts.patch.schema import CheckResult, Patch, PatchFile

REPOSITORY = "acme/widgets"
GROUP = build_group((11, 12, 13))
SECTIONS = (
    "## In one sentence",
    "## What we saw",
    "## What changes",
    "## Why this fix",
    "## How we tested it",
    "## Not fixed and why",
    "## Risk",
    "Run cost: USD 0.05",
)
PATCH = Patch(
    mode=RunMode.IMPROVEMENT,
    group_fingerprint=GROUP.fingerprint,
    rung=GuardrailRung.LINT_RULE,
    failure_cause=FailureCause.IGNORED_INSTRUCTION,
    risk_tier=RiskTier.STANDARD,
    title="stop any in the api",
    summary="Reviewers keep asking to avoid any. A lint rule now flags it before review.",
    reasoning=(
        "A lint rule is enforced by a tool, so nobody has to remember it.\n\n"
        "- Another sentence in AGENTS.md: rejected, the rule already exists and was ignored.\n"
        "- A type change: rejected, too large for one pull request."
    ),
    files=(
        PatchFile(
            path="eslint.config.js",
            action=PatchAction.REPLACE,
            content="rules: no-explicit-any\n",
            reason="Turns the any rule on for the api folder.",
        ),
        PatchFile(
            path="AGENTS.md",
            action=PatchAction.REPLACE,
            content="Lint enforces no any.\n",
            reason="Points to the new rule.",
        ),
    ),
    evidence_urls=tuple(finding.url for finding in GROUP.findings),
    report_only_notes=("Permissions: needs a maintainer to change the bot settings.",),
)


def render_group_body() -> str:
    return render_pull_request_body(
        BodyInput(repository=REPOSITORY, patch=PATCH, group=GROUP, cost_in_dollars=0.05, trial=None)
    )


def test_a_complete_body_has_every_section_in_order() -> None:
    body = render_group_body()
    positions = [body.index(section) for section in SECTIONS]

    assert positions == sorted(positions)


def test_the_body_explains_the_fix_in_plain_words() -> None:
    body = render_group_body()

    assert "A lint rule now flags it before review." in body
    assert "- [#11](https://github.com/acme/widgets/pull/11#rf11): CodeRabbit, `reviewer`" in body
    assert "- `eslint.config.js` (replace, 1 line): Turns the any rule on" in body
    assert "- **Chosen fix:** a lint rule, so a tool flags the mistake automatically." in body
    assert "an instruction already exists but agents did not follow it" in body
    assert "- A type change: rejected, too large for one pull request." in body
    assert "- Permissions: needs a maintainer" in body
    assert "Not run in the agent job" in body
    assert "Standard risk" in body
    assert "revert the merge commit" in body
    assert COMMENT_BODY not in body


def test_a_vaccine_body_lists_the_failing_audit_checks_with_their_detail() -> None:
    audit = HarnessAudit(
        repository=REPOSITORY,
        detected_tools=(),
        harness_paths=(),
        checks=(
            AuditCheck(
                id="formatter_configured",
                layer=HarnessLayer.LINT_AND_FORMAT,
                title="A formatter is configured",
                is_passing=False,
                detail="No formatter configuration was found at the root.",
            ),
        ),
        score=40,
    )
    patch = PATCH.model_copy(
        update={
            "mode": RunMode.INITIAL_VACCINE,
            "group_fingerprint": None,
            "evidence_urls": (),
            "audit_check_ids": ("formatter_configured",),
            "check_results": (CheckResult(command="lint", is_passing=True, output_excerpt=""),),
        }
    )

    body = render_pull_request_body(
        BodyInput(
            repository=REPOSITORY,
            patch=patch,
            group=None,
            cost_in_dollars=0.05,
            trial=None,
            audit=audit,
        )
    )

    assert "- `formatter_configured`: A formatter is configured. No formatter configuration" in body
    assert "found 1 gap to close" in body
    assert build_pull_request_title(patch, REPOSITORY) == "Antibody: stop any in the api"
