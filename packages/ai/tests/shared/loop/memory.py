from antibody.ai.engineer.paths import MEMORY_PATH
from antibody.ai.memory.file.parse import parse_memory_text
from antibody.ai.shared.loop.memory import find_memory_damage
from antibody.ai.shared.loop.reasons import MEMORY_EMPTIED_DROP_REASON
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch, PatchFile

CURRENT = parse_memory_text("## Overview\n\n- A web shop.\n\n## Stack\n\n- python\n")


def build_memory_patch(allowed_patch: Patch, change: PatchFile) -> Patch:
    return allowed_patch.model_copy(update={"files": (change,)})


def build_memory_change(
    content: str | None, action: PatchAction = PatchAction.REPLACE
) -> PatchFile:
    return PatchFile(path=MEMORY_PATH, action=action, content=content, reason="Records lessons.")


def find_damage(allowed_patch: Patch, current: MemoryFile, change: PatchFile) -> str | None:
    return find_memory_damage(current, build_memory_patch(allowed_patch, change))


def test_a_skeleton_that_empties_filled_sections_is_dropped(allowed_patch: Patch) -> None:
    skeleton = "# Antibody memory\n\n## Overview\n\n## Stack\n\n## Open questions\n\n- One thing.\n"

    damage = find_damage(allowed_patch, CURRENT, build_memory_change(skeleton))

    assert damage == MEMORY_EMPTIED_DROP_REASON


def test_deleting_a_filled_memory_is_dropped(allowed_patch: Patch) -> None:
    change = build_memory_change(None, PatchAction.DELETE)

    assert find_damage(allowed_patch, CURRENT, change) == MEMORY_EMPTIED_DROP_REASON


def test_an_unreadable_memory_file_is_dropped(allowed_patch: Patch) -> None:
    change = build_memory_change("## Not a section\n\n- x\n")

    assert find_damage(allowed_patch, CURRENT, change) == MEMORY_EMPTIED_DROP_REASON


def test_a_section_edit_that_keeps_the_rest_is_allowed(allowed_patch: Patch) -> None:
    content = "## Overview\n\n- A web shop.\n\n## Stack\n\n- python\n- postgres\n"

    assert find_damage(allowed_patch, CURRENT, build_memory_change(content)) is None


def test_a_patch_without_memory_is_allowed(allowed_patch: Patch) -> None:
    assert find_memory_damage(CURRENT, allowed_patch) is None


def test_an_empty_memory_may_be_filled_or_left_empty(allowed_patch: Patch) -> None:
    empty = parse_memory_text("")
    change = build_memory_change("## Overview\n\n- A web shop.\n")

    assert find_damage(allowed_patch, empty, change) is None
