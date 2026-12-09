from antibody.ai.engineer.alternatives import UNWRITABLE_TIERS, render_writable_suggestions
from antibody.ai.engineer.change import find_change_problem
from antibody.ai.engineer.limits import PATCH_LINES_MAX_COUNT
from antibody.ai.engineer.messages import (
    NEVER_TIER_REASON,
    PATCH_FULL_REASON,
    REPORT_ONLY_NOTE,
    REPORT_ONLY_REASON,
    TIER_CONFLICT_REASON,
)
from antibody.ai.engineer.paths import MEMORY_PATH
from antibody.ai.engineer.schema import EngineerDependencies, StagedChanges, WriteOutcome
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.limits import FILES_MAX_COUNT
from antibody.contracts.patch.schema import PatchFile


def find_locked_tier(staged: StagedChanges) -> RiskTier | None:
    """Find the tier the staged files already commit the patch to.

    Args:
        staged: The changes staged so far.

    Returns:
        The tier of the staged files, ignoring the memory file, or None when none is staged.
    """
    tiers = {tier for path, tier in staged.tiers.items() if path != MEMORY_PATH}

    return next(iter(tiers), None)


def find_highest_tier(staged: StagedChanges) -> RiskTier:
    """Find the highest tier among the staged files.

    Args:
        staged: The changes staged so far.

    Returns:
        Sensitive when any staged file is sensitive, otherwise standard.
    """
    if RiskTier.SENSITIVE in staged.tiers.values():
        return RiskTier.SENSITIVE

    return RiskTier.STANDARD


def count_staged_lines(staged: StagedChanges, change: PatchFile) -> int:
    """Count the content lines the patch would hold with a change added.

    Args:
        staged: The changes staged so far.
        change: The change about to be staged.

    Returns:
        The total number of content lines.
    """
    files = {**staged.files, change.path: change}

    return sum(len((file.content or "").splitlines()) for file in files.values())


def is_patch_full(staged: StagedChanges, change: PatchFile) -> bool:
    """Tell whether adding a change would pass the file or line limit.

    Args:
        staged: The changes staged so far.
        change: The change about to be staged.

    Returns:
        True when the patch would be over a limit.
    """
    file_count = len({*staged.files, change.path})

    return (
        file_count > FILES_MAX_COUNT or count_staged_lines(staged, change) > PATCH_LINES_MAX_COUNT
    )


def is_tier_conflict(staged: StagedChanges, change: PatchFile, tier: RiskTier) -> bool:
    """Tell whether a change would mix risk tiers in one patch.

    Args:
        staged: The changes staged so far.
        change: The change about to be staged.
        tier: The tier the allowlist gave the change.

    Returns:
        True when the patch is committed to another tier. The memory file may join any patch.
    """
    locked_tier = find_locked_tier(staged)

    return change.path != MEMORY_PATH and locked_tier is not None and locked_tier is not tier


def find_refusal(staged: StagedChanges, change: PatchFile, tier: RiskTier) -> str | None:
    """Find the reason a change cannot be staged.

    Args:
        staged: The changes staged so far.
        change: The change about to be staged.
        tier: The tier the allowlist gave the change.

    Returns:
        The refusal reason, or None when the change can be staged.
    """
    if tier is RiskTier.NEVER:
        return NEVER_TIER_REASON

    if tier is RiskTier.REPORT_ONLY:
        return REPORT_ONLY_REASON

    if is_tier_conflict(staged, change, tier):
        return TIER_CONFLICT_REASON

    if is_patch_full(staged, change):
        return PATCH_FULL_REASON

    return None


def stage_file(dependencies: EngineerDependencies, change: PatchFile) -> WriteOutcome:
    """Stage a file change when the injected path policy allows it.

    Args:
        dependencies: The run dependencies holding the policy and the staged changes.
        change: The file change the engineer proposes.

    Returns:
        Whether the change was staged and its tier, or a typed refusal.
    """
    staged = dependencies.staged
    tier = dependencies.path_policy.classify_path(change.path)

    refusal = find_refusal(staged, change, tier)

    if refusal is None:
        refusal = dependencies.path_policy.find_content_refusal(change.path, change.content)

    if refusal is None and change.path != MEMORY_PATH:
        current = dependencies.repository_reader.read_file(change.path)
        refusal = find_change_problem(current, change)

    if refusal is not None and tier in UNWRITABLE_TIERS:
        refusal += render_writable_suggestions(dependencies)

    if refusal is not None:
        if tier is RiskTier.REPORT_ONLY:
            staged.report_only_notes.append(
                REPORT_ONLY_NOTE.format(path=change.path, reason=change.reason)
            )

        return WriteOutcome(
            path=change.path, is_staged=False, risk_tier=tier, refusal_reason=refusal
        )

    staged.files[change.path] = change
    staged.tiers[change.path] = tier

    return WriteOutcome(path=change.path, is_staged=True, risk_tier=tier, refusal_reason=None)
