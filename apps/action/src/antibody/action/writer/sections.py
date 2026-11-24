from antibody.action.writer.evidence import count_sources, render_evidence
from antibody.action.writer.limits import (
    NO_LEFTOVER_TEXT,
    NOT_RUN_TEXT,
    REVERT_TEXT,
    SENSITIVE_RISK_TEXT,
    STANDARD_RISK_TEXT,
)
from antibody.action.writer.neutralize import neutralize_text, render_code_span
from antibody.action.writer.plural import count_noun
from antibody.action.writer.schema import BodyInput
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import PatchFile
from antibody.trial.compare.count import describe_trial_result


def render_sentence(body_input: BodyInput) -> str:
    """Say what recurred and what now happens, in one sentence, from counts only."""
    group = body_input.group

    if group is None:
        gaps = count_noun(len(body_input.patch.audit_check_ids), "gap")

        return f"Antibody audited the harness of this repository and found {gaps} to close."

    count = group.pull_request_count

    return (
        f"This problem appeared in {count_noun(count, 'pull request')} ({count_sources(group)}) "
        "and the harness now catches it before review."
    )


def render_seen(body_input: BodyInput) -> str:
    """Give the engineer's plain summary, then the evidence behind it."""
    summary = neutralize_text(body_input.patch.summary, body_input.repository)

    return f"{summary}\n\n{render_evidence(body_input)}"


def count_lines(file: PatchFile) -> int:
    """Count the lines a patch file writes."""
    return len((file.content or "").splitlines())


def render_changes(body_input: BodyInput) -> str:
    """List each changed file with its action, line count and reason."""
    repository = body_input.repository

    return "\n".join(
        f"- {render_code_span(file.path)} ({file.action.value}, "
        f"{count_noun(count_lines(file), 'line')}): {neutralize_text(file.reason, repository)}"
        for file in body_input.patch.files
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
