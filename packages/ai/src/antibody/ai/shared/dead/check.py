from antibody.ai.engineer.schema import RepositoryReader
from antibody.ai.shared.dead.empty import find_empty_change_reason
from antibody.ai.shared.dead.imports import find_missing_import_problem
from antibody.ai.shared.dead.structural import find_structural_problem
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch


def find_dead_change_reason(reader: RepositoryReader, patch: Patch) -> str | None:
    """Find a patch that ships nothing that works: blanks, empty rule engines, dead references.

    Args:
        reader: The repository reader of the run. No repository code is run.
        patch: The patch to check.

    Returns:
        A fixed sentence the engineer can act on, or None when the patch is alive.
    """
    empty_reason = find_empty_change_reason(patch)

    if empty_reason is not None:
        return empty_reason

    for file in patch.files:
        if file.action is PatchAction.DELETE:
            continue

        problem = find_structural_problem(reader, patch, file) or find_missing_import_problem(
            reader, patch, file
        )

        if problem is not None:
            return problem

    return None
