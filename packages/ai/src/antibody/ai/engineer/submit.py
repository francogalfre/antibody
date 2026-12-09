from pydantic import ValidationError
from pydantic_ai import ModelRetry, RunContext

from antibody.ai.engineer.messages import (
    INVALID_PATCH_MESSAGE,
    NOTHING_STAGED_MESSAGE,
    UNKNOWN_EVIDENCE_MESSAGE,
)
from antibody.ai.engineer.schema import (
    EngineerDependencies,
    NoChangeNeeded,
    NoChangeReason,
    Submission,
)
from antibody.ai.engineer.stage import find_highest_tier
from antibody.ai.engineer.thin import find_thin_parts
from antibody.ai.shared.safety.dash import remove_em_dashes
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.limits import REPORT_ONLY_NOTES_MAX_COUNT
from antibody.contracts.patch.schema import Patch


def find_unknown_evidence(case_file: CaseFile, submission: Submission) -> list[str]:
    """Find cited evidence that the case file does not contain.

    Args:
        case_file: The evidence the engineer was given.
        submission: What the engineer wants to submit.

    Returns:
        The finding urls and audit check ids that do not exist.
    """
    findings = case_file.group.findings if case_file.group else ()
    checks = case_file.audit.checks if case_file.audit else ()

    known_urls = {finding.url for finding in findings}
    known_ids = {check.id for check in checks}

    unknown_urls = [url for url in submission.evidence_urls if url not in known_urls]
    unknown_ids = [check for check in submission.audit_check_ids if check not in known_ids]

    return [*unknown_urls, *unknown_ids]


def build_patch(dependencies: EngineerDependencies, submission: Submission) -> Patch:
    """Build the patch from the staged files and the submission.

    Args:
        dependencies: The run dependencies holding the staged changes.
        submission: Title, summary, reasoning, rung and evidence.

    Returns:
        The patch, with the highest staged tier as its risk tier.
    """
    staged = dependencies.staged
    case_file = dependencies.case_file

    return Patch(
        mode=case_file.mode,
        group_fingerprint=case_file.group.fingerprint if case_file.group else None,
        rung=submission.rung,
        failure_cause=submission.failure_cause,
        risk_tier=find_highest_tier(staged),
        title=remove_em_dashes(submission.title),
        summary=remove_em_dashes(submission.summary),
        reasoning=remove_em_dashes(submission.reasoning),
        agent_before=remove_em_dashes(submission.agent_before),
        agent_after=remove_em_dashes(submission.agent_after),
        files=tuple(staged.files.values()),
        evidence_urls=submission.evidence_urls,
        audit_check_ids=submission.audit_check_ids,
        check_results=tuple(staged.check_results),
        report_only_notes=tuple(
            remove_em_dashes(note)
            for note in [*submission.not_fixed, *staged.report_only_notes][
                :REPORT_ONLY_NOTES_MAX_COUNT
            ]
        ),
    )


def submit_changes(run_context: RunContext[EngineerDependencies], submission: Submission) -> Patch:
    """Finish the run with a patch built from everything you staged.

    Args:
        run_context: Run context holding the injected dependencies.
        submission: Title, summary, reasoning, rung and the evidence you cite.

    Returns:
        The final patch.

    Raises:
        ModelRetry: When nothing is staged, the evidence is unknown, the explanation is too
            thin or the patch is invalid.
    """
    dependencies = run_context.deps

    if not dependencies.staged.files:
        raise ModelRetry(NOTHING_STAGED_MESSAGE)

    unknown_evidence = find_unknown_evidence(dependencies.case_file, submission)

    if unknown_evidence:
        raise ModelRetry(UNKNOWN_EVIDENCE_MESSAGE.format(unknown=", ".join(unknown_evidence)))

    thin_parts = find_thin_parts(dependencies.staged, submission)

    if thin_parts:
        raise ModelRetry(" ".join(thin_parts))

    try:
        return build_patch(dependencies, submission)

    except ValidationError as error:
        messages = "; ".join(detail["msg"] for detail in error.errors())
        raise ModelRetry(INVALID_PATCH_MESSAGE.format(details=messages)) from error


def decline_changes(no_change: NoChangeReason) -> NoChangeNeeded:
    """Finish the run without a change when no change is warranted.

    Args:
        no_change: The reason, in your own words.

    Returns:
        The no-change outcome.
    """
    return NoChangeNeeded(reason=no_change.reason)
