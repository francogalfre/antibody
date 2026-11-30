from antibody.action.writer.evidence import count_sources
from antibody.action.writer.limits import (
    NO_LEFTOVER_TEXT,
    NOT_RUN_TEXT,
    REVERT_TEXT,
    SENSITIVE_RISK_TEXT,
    STANDARD_RISK_TEXT,
)
from antibody.action.writer.names import CAUSE_DESCRIPTIONS, RUNG_DESCRIPTIONS
from antibody.action.writer.neutralize import neutralize_text, render_code_span
from antibody.action.writer.schema import BodyInput
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import PatchFile
from antibody.trial.compare.count import describe_trial_result


def render_recurrence(body_input: BodyInput) -> str:
    """Say what recurred, from counts only."""
    group = body_input.group

    if group is None:
        gaps = len(body_input.patch.audit_check_ids)

        return f"Antibody audited the harness of this repository and found {gaps} gaps to close."

    count = group.pull_request_count

    return (
        f"This problem appeared in {count} pull requests: {count_sources(group)}. "
        "The harness now catches it before review."
    )


def render_sentence(body_input: BodyInput) -> str:
    """Say in plain words what recurred and what now happens."""
    summary = neutralize_text(body_input.patch.summary, body_input.repository)

    return f"{render_recurrence(body_input)}\n\n{summary}"


def count_lines(file: PatchFile) -> int:
    """Count the lines a patch file writes."""
    return len((file.content or "").splitlines())


def render_changes(body_input: BodyInput) -> str:
    """List each changed file with its action, line count and reason."""
    repository = body_input.repository

    return "\n".join(
        f"- {render_code_span(file.path)} ({file.action.value}, {count_lines(file)} lines): "
        f"{neutralize_text(file.reason, repository)}"
        for file in body_input.patch.files
    )


def render_why(body_input: BodyInput) -> str:
    """Name the rung and the cause in plain words, then the alternatives the engineer weighed."""
    patch = body_input.patch
    reasoning = neutralize_text(patch.reasoning, body_input.repository)

    return (
        f"- Chosen fix: {RUNG_DESCRIPTIONS[patch.rung]}.\n"
        f"- Why agents kept getting this wrong: {CAUSE_DESCRIPTIONS[patch.failure_cause]}\n\n"
        f"{reasoning}"
    )


def render_tests(body_input: BodyInput) -> str:
    """Report the checks that ran and the trial counts, honestly."""
    lines = [
        f"- {render_code_span(result.command)}: {'passed' if result.is_passing else 'failed'}"
        for result in body_input.patch.check_results
    ]

    if body_input.trial is not None:
        lines.append(f"- {describe_trial_result(body_input.trial)}")

    if not body_input.patch.check_results:
        lines.insert(0, NOT_RUN_TEXT)

    return "\n".join(lines)


def render_not_fixed(body_input: BodyInput) -> str:
    """List what this change leaves unfixed and why, or say that nothing is left."""
    notes = body_input.patch.report_only_notes

    if not notes:
        return NO_LEFTOVER_TEXT

    repository = body_input.repository

    return "\n".join(f"- {neutralize_text(note, repository)}" for note in notes)


def render_risk(body_input: BodyInput) -> str:
    """Explain the risk tier of the pull request."""
    if body_input.patch.risk_tier is RiskTier.SENSITIVE:
        return SENSITIVE_RISK_TEXT

    return STANDARD_RISK_TEXT


def render_footer(body_input: BodyInput) -> str:
    """Give the revert instructions and the run cost."""
    return "\n\n".join([REVERT_TEXT, f"Run cost: USD {body_input.cost_in_dollars:.2f}"])
