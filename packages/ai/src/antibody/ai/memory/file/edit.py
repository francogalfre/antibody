from antibody.ai.memory.file.errors import (
    MemoryLineNotFoundError,
    MemorySectionOverBudgetError,
    MemoryTotalOverBudgetError,
)
from antibody.ai.memory.file.guard import ensure_no_verbatim_copy
from antibody.ai.memory.file.limits import MAXIMUM_LINES_PER_SECTION, MAXIMUM_TOTAL_LINES
from antibody.ai.memory.file.lines import ensure_lines_are_well_formed
from antibody.ai.memory.file.schema import SectionEdit
from antibody.contracts.memory.schema import MemoryFile, MemorySection


def _replace_section(memory: MemoryFile, edit: SectionEdit, lines: tuple[str, ...]) -> MemoryFile:
    sections = tuple(
        MemorySection(name=section.name, lines=lines)
        if section.name == edit.section_name
        else section
        for section in memory.sections
    )
    return MemoryFile(sections=sections)


def _ensure_within_budget(memory: MemoryFile) -> None:
    for section in memory.sections:
        if len(section.lines) > MAXIMUM_LINES_PER_SECTION[section.name]:
            message = f"Section {section.name.value} is over its line budget"
            raise MemorySectionOverBudgetError(message)

    if sum(len(section.lines) for section in memory.sections) > MAXIMUM_TOTAL_LINES:
        message = "Memory is over its total line budget"
        raise MemoryTotalOverBudgetError(message)


def _apply_guarded_lines(
    memory: MemoryFile, edit: SectionEdit, lines: tuple[str, ...]
) -> MemoryFile:
    ensure_lines_are_well_formed(edit.lines)
    ensure_no_verbatim_copy(edit.lines, edit.comment_bodies)
    updated = _replace_section(memory, edit, lines)
    _ensure_within_budget(updated)

    return updated


def _read_section_lines(memory: MemoryFile, edit: SectionEdit) -> tuple[str, ...]:
    return next(section.lines for section in memory.sections if section.name == edit.section_name)


def replace_section_lines(memory: MemoryFile, edit: SectionEdit) -> MemoryFile:
    """Replace every line of one section.

    Args:
        memory: Current memory file.
        edit: Section to replace, its new lines and the comment bodies to guard against.

    Returns:
        A new memory file, other sections untouched.

    Raises:
        MemoryLineBreakError: When a line contains a line break.
        MemoryLineHeadingError: When a line starts with a heading marker.
        MemoryLineTooLongError: When a line exceeds the maximum length.
        MemoryVerbatimCopyError: When a line copies comment text.
        MemorySectionOverBudgetError: When the section would exceed its budget.
        MemoryTotalOverBudgetError: When the file would exceed the total budget.
    """
    return _apply_guarded_lines(memory, edit, edit.lines)


def append_section_lines(memory: MemoryFile, edit: SectionEdit) -> MemoryFile:
    """Append lines to the end of one section.

    Args:
        memory: Current memory file.
        edit: Section to extend, the lines to add and the comment bodies to guard against.

    Returns:
        A new memory file, other sections untouched.

    Raises:
        MemoryLineBreakError: When a line contains a line break.
        MemoryLineHeadingError: When a line starts with a heading marker.
        MemoryLineTooLongError: When a line exceeds the maximum length.
        MemoryVerbatimCopyError: When a line copies comment text.
        MemorySectionOverBudgetError: When the section would exceed its budget.
        MemoryTotalOverBudgetError: When the file would exceed the total budget.
    """
    combined = (*_read_section_lines(memory, edit), *edit.lines)
    return _apply_guarded_lines(memory, edit, combined)


def remove_section_lines(memory: MemoryFile, edit: SectionEdit) -> MemoryFile:
    """Remove exact lines from one section.

    Args:
        memory: Current memory file.
        edit: Section to shrink and the lines to remove. Comment bodies are ignored.

    Returns:
        A new memory file, other sections untouched.

    Raises:
        MemoryLineNotFoundError: When a line to remove is not in the section.
    """
    current = _read_section_lines(memory, edit)
    missing = [line for line in edit.lines if line not in current]

    if missing:
        message = f"Line not found in section {edit.section_name.value}: {missing[0]}"
        raise MemoryLineNotFoundError(message)

    remaining = tuple(line for line in current if line not in edit.lines)

    return _replace_section(memory, edit, remaining)
