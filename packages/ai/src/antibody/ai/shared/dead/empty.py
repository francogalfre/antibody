from antibody.ai.engineer.paths import MEMORY_PATH
from antibody.ai.shared.dead.messages import EMPTY_CHANGE_REASON
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch


def find_empty_change_reason(patch: Patch) -> str | None:
    """Explain that a patch writes nothing but blanks, memory aside.

    Args:
        patch: The patch to check.

    Returns:
        A fixed sentence when every written file other than the memory is empty or only
        whitespace, otherwise None. A patch without such files, or one that deletes, is fine.
    """
    written_files = tuple(
        file
        for file in patch.files
        if file.path != MEMORY_PATH and file.action is not PatchAction.DELETE
    )

    if not written_files:
        return None

    if all(not (file.content or "").strip() for file in written_files):
        return EMPTY_CHANGE_REASON

    return None
