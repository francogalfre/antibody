from antibody.ai.engineer.limits import (
    ALTERNATIVE_BULLET_PREFIXES,
    FILE_REASON_MAX_CHARACTERS,
    SUMMARY_MAX_CHARACTERS,
    SUMMARY_MIN_CHARACTERS,
)
from antibody.ai.engineer.messages import (
    LONG_FILE_REASON_MESSAGE,
    MISSING_AGENT_BEHAVIOR_MESSAGE,
    MISSING_ALTERNATIVES_MESSAGE,
    THIN_SUMMARY_MESSAGE,
)
from antibody.ai.engineer.schema import StagedChanges, Submission
from antibody.contracts.patch.schema import PatchFile


def is_summary_well_sized(summary: str) -> bool:
    """Tell whether a summary is long enough to explain itself and short enough to read."""
    return SUMMARY_MIN_CHARACTERS <= len(summary.strip()) <= SUMMARY_MAX_CHARACTERS


def has_alternative(reasoning: str) -> bool:
    """Tell whether the reasoning has at least one bullet line naming a rejected option."""
    return any(
        line.lstrip().startswith(ALTERNATIVE_BULLET_PREFIXES) for line in reasoning.splitlines()
    )


def is_file_reason_short(file: PatchFile) -> bool:
    """Tell whether the reason of a file is one line within the limit."""
    return len(file.reason) <= FILE_REASON_MAX_CHARACTERS and "\n" not in file.reason.strip()


def find_thin_parts(staged: StagedChanges, submission: Submission) -> list[str]:
    """Find the parts of a submission that are too thin or too loose to publish.

    Args:
        staged: The files staged so far.
        submission: What the engineer wants to submit.

    Returns:
        Fixed sentences, one per problem, to send back to the engineer.
    """
    problems: list[str] = []

    if not is_summary_well_sized(submission.summary):
        problems.append(
            THIN_SUMMARY_MESSAGE.format(
                minimum=SUMMARY_MIN_CHARACTERS, maximum=SUMMARY_MAX_CHARACTERS
            )
        )

    if not has_alternative(submission.reasoning):
        problems.append(MISSING_ALTERNATIVES_MESSAGE)

    if not (submission.agent_before.strip() and submission.agent_after.strip()):
        problems.append(MISSING_AGENT_BEHAVIOR_MESSAGE)

    long_paths = [file.path for file in staged.files.values() if not is_file_reason_short(file)]

    if long_paths:
        problems.append(
            LONG_FILE_REASON_MESSAGE.format(
                maximum=FILE_REASON_MAX_CHARACTERS, paths=", ".join(long_paths)
            )
        )

    return problems
