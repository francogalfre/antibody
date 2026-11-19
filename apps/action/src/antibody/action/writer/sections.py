from antibody.action.writer.evidence import count_sources, render_evidence_links
from antibody.action.writer.limits import (
    COMMANDS_TEXT,
    REVERT_TEXT,
    SENSITIVE_RISK_TEXT,
    STANDARD_RISK_TEXT,
)
from antibody.action.writer.neutralize import neutralize_text
from antibody.action.writer.schema import BodyInput
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import PatchFile
from antibody.trial.compare.count import describe_trial_result


def render_sentence(body_input: BodyInput) -> str:
    """Say in one sentence what recurred and what changes."""
    group = body_input.group

    if group is None:
        gaps = len(body_input.patch.audit_check_ids)
        return f"Antibody audited the harness of this repository and found {gaps} gaps to close."

    count = group.pull_request_count
    return (
        f"This problem appeared in {count} pull requests: {count_sources(group)}. "
        "The harness now catches it before review."
    )


def count_lines(file: PatchFile) -> int:
    """Count the lines a patch file writes."""
    return len((file.content or "").splitlines())


def render_changes(body_input: BodyInput) -> str:
    """List each changed file with its action, line count and reason."""
    return "\n".join(
        f"- `{file.path}` ({file.action.value}, {count_lines(file)} lines): "
        f"{neutralize_text(file.reason)}"
        for file in body_input.patch.files
    )


def render_tests(body_input: BodyInput) -> str:
    """Report the checks that ran and the trial counts, honestly."""
    lines = [
        f"- `{neutralize_text(result.command)}`: {'passed' if result.is_passing else 'failed'}"
        for result in body_input.patch.check_results
    ]

    if body_input.trial is not None:
        lines.append(f"- {describe_trial_result(body_input.trial)}")

    return "\n".join(lines) or "No check ran on this change."


def render_risk(body_input: BodyInput) -> str:
    """Explain the risk tier of the pull request."""
    if body_input.patch.risk_tier is RiskTier.SENSITIVE:
        return SENSITIVE_RISK_TEXT

    return STANDARD_RISK_TEXT


def render_footer(body_input: BodyInput) -> str:
    """Give the revert instructions, the run cost and the commands."""
    return "\n\n".join(
        [REVERT_TEXT, f"Run cost: USD {body_input.cost_in_dollars:.2f}", COMMANDS_TEXT]
    )


def render_evidence(body_input: BodyInput) -> str:
    """Render the evidence line."""
    return render_evidence_links(body_input) or "No linked evidence."
