from antibody.ai.engineer.paths import MEMORY_PATH
from antibody.ai.memory.file.errors import MemoryFormatError
from antibody.ai.memory.file.parse import parse_memory_text
from antibody.ai.shared.loop.reasons import MEMORY_EMPTIED_DROP_REASON
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch, PatchFile


def find_memory_file(patch: Patch) -> PatchFile | None:
    """Find the change to the memory file in a patch.

    Args:
        patch: The patch to look in.

    Returns:
        The memory file change, or None when the patch does not touch the memory.
    """
    return next((file for file in patch.files if file.path == MEMORY_PATH), None)


def list_non_empty_sections(memory: MemoryFile) -> frozenset[str]:
    """List the names of the sections that hold at least one line.

    Args:
        memory: A parsed memory file.

    Returns:
        The section names with lines.
    """
    return frozenset(section.name.value for section in memory.sections if section.lines)


def is_memory_emptied(current: MemoryFile, change: PatchFile) -> bool:
    """Tell whether a memory change deletes the file or empties a section that had lines.

    Args:
        current: The memory the run started from.
        change: The patch change to the memory file.

    Returns:
        True when a section with lines before has none after. An unreadable file counts.
    """
    if change.action is PatchAction.DELETE or change.content is None:
        return bool(list_non_empty_sections(current))

    try:
        proposed = parse_memory_text(change.content)

    except MemoryFormatError:
        return True

    return not list_non_empty_sections(current) <= list_non_empty_sections(proposed)


def find_memory_damage(current: MemoryFile, patch: Patch) -> str | None:
    """Find the fixed sentence for a patch that damages the memory.

    Args:
        current: The memory the run started from.
        patch: The patch to check.

    Returns:
        A fixed sentence, or None when the memory is untouched or only grows and changes.
    """
    change = find_memory_file(patch)

    if change is None or not is_memory_emptied(current, change):
        return None

    return MEMORY_EMPTIED_DROP_REASON
