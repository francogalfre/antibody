from pydantic_ai import RunContext

from antibody.ai.engineer.schema import EngineerDependencies, HarnessInventory, WriteOutcome
from antibody.ai.engineer.stage import stage_file
from antibody.contracts.patch.schema import PatchFile


def list_harness(run_context: RunContext[EngineerDependencies]) -> HarnessInventory:
    """List the harness files of the repository and the tools detected in it.

    Args:
        run_context: Run context holding the injected dependencies.

    Returns:
        Harness file paths with their kind, and the detected tools.
    """
    return run_context.deps.harness_catalog.list_harness()


def write_harness_file(
    run_context: RunContext[EngineerDependencies], change: PatchFile
) -> WriteOutcome:
    """Stage one file change. Only paths the write allowlist accepts are staged.

    Args:
        run_context: Run context holding the injected dependencies.
        change: Path, action, full new content and the reason for the change.

    Returns:
        Whether the change was staged and its risk tier, or the reason it was refused.
    """
    return stage_file(run_context.deps, change)
