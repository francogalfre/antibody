from pathlib import PurePosixPath

import structlog
from pydantic_ai import RunContext

from antibody.ai.engineer.compose import compose_patch_file
from antibody.ai.engineer.limits import HARNESS_ENTRIES_MAX_COUNT
from antibody.ai.engineer.messages import ALREADY_STAGED_REASON, MEMORY_WHOLE_WRITE_REASON
from antibody.ai.engineer.paths import MEMORY_PATH
from antibody.ai.engineer.schema import EngineerDependencies, HarnessListing, WriteOutcome
from antibody.ai.engineer.stage import stage_file
from antibody.contracts.patch.enums import PatchAction

logger = structlog.get_logger()


def list_harness(run_context: RunContext[EngineerDependencies]) -> HarnessListing:
    """List the first harness files of the repository and the tools detected in it.

    Args:
        run_context: Run context holding the injected dependencies.

    Returns:
        Up to the listing cap of harness file paths with their kind, how many exist, and the
        detected tools.
    """
    inventory = run_context.deps.harness_catalog.list_harness()

    return HarnessListing(
        entries=inventory.entries[:HARNESS_ENTRIES_MAX_COUNT],
        total_entry_count=len(inventory.entries),
        detected_tools=inventory.detected_tools,
    )


def write_harness_file(
    run_context: RunContext[EngineerDependencies],
    path: str,
    action: PatchAction,
    reason: str,
    content: str | None = None,
) -> WriteOutcome:
    """Stage one file change. Only paths the write allowlist accepts are staged.

    Args:
        run_context: Run context holding the injected dependencies.
        path: Path relative to the repository root.
        action: create, replace or delete.
        reason: One line saying why the file changes.
        content: The full new text of the file. Leave it out only for delete.

    Returns:
        Whether the change was staged and its risk tier, or the reason it was refused. The
        memory file is always refused here, memory is edited with update_memory. A path
        already staged in this pass is refused too.
    """
    change = compose_patch_file(path, action, content, reason)

    if isinstance(change, str):
        logger.info("engineer.write_refused", path=path, reason=change)

        return WriteOutcome(path=path, is_staged=False, risk_tier=None, refusal_reason=change)

    if PurePosixPath(change.path) == PurePosixPath(MEMORY_PATH):
        return WriteOutcome(
            path=change.path,
            is_staged=False,
            risk_tier=None,
            refusal_reason=MEMORY_WHOLE_WRITE_REASON,
        )

    activity = run_context.deps.activity

    if change.path in activity.written_paths:
        return WriteOutcome(
            path=change.path, is_staged=False, risk_tier=None, refusal_reason=ALREADY_STAGED_REASON
        )

    outcome = stage_file(run_context.deps, change)

    if outcome.is_staged:
        activity.written_paths.add(change.path)

    else:
        logger.info("engineer.write_refused", path=path, reason=outcome.refusal_reason)

    return outcome
