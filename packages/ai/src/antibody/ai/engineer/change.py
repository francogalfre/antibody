from antibody.ai.engineer.limits import REWRITE_MIN_LINES, REWRITE_REMOVED_FRACTION_MAX
from antibody.ai.engineer.messages import (
    MISSING_FILE_REASON,
    NO_OP_REASON,
    WHOLE_REWRITE_REASON,
)
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import PatchFile


def is_whole_rewrite(current: str, proposed: str) -> bool:
    """Tell whether a proposed file drops most of the lines of a long current file.

    Args:
        current: The current content of the file.
        proposed: The proposed content.

    Returns:
        True when the file is long enough and more than the allowed share of its lines is gone.
    """
    current_lines = current.splitlines()

    if len(current_lines) < REWRITE_MIN_LINES:
        return False

    kept_lines = set(proposed.splitlines())
    removed_count = sum(1 for line in current_lines if line not in kept_lines)

    return removed_count / len(current_lines) > REWRITE_REMOVED_FRACTION_MAX


def find_change_problem(current: str | None, change: PatchFile) -> str | None:
    """Find why a file change is a no-op or a whole rewrite of an existing file.

    Args:
        current: The current content of the file, or None when it does not exist.
        change: The proposed change.

    Returns:
        A fixed sentence, or None when the change is a real edit or a new file. Replacing or
        deleting a file that does not exist is a problem too.
    """
    if current is None and change.action is not PatchAction.CREATE:
        return MISSING_FILE_REASON.format(path=change.path, action=change.action.value)

    if current is None or change.action is PatchAction.DELETE or change.content is None:
        return None

    if change.content.strip() == current.strip():
        return NO_OP_REASON

    if is_whole_rewrite(current, change.content):
        return WHOLE_REWRITE_REASON

    return None
