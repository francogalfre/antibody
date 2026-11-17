import pytest

from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.memory.schema import MemoryFile, MemorySection
from antibody.memory.file.edit import (
    append_section_lines,
    remove_section_lines,
    replace_section_lines,
)
from antibody.memory.file.errors import (
    MemoryLineNotFoundError,
    MemorySectionOverBudgetError,
    MemoryTotalOverBudgetError,
    MemoryVerbatimCopyError,
)
from antibody.memory.file.limits import MAXIMUM_LINES_PER_SECTION
from antibody.memory.file.schema import SectionEdit


def build_memory(**lines_by_name: tuple[str, ...]) -> MemoryFile:
    return MemoryFile(
        sections=tuple(
            MemorySection(name=name, lines=lines_by_name.get(name.value, ()))
            for name in MemorySectionName
        )
    )


def read_lines(memory: MemoryFile, name: MemorySectionName) -> tuple[str, ...]:
    return next(section.lines for section in memory.sections if section.name == name)


def test_replace_changes_only_the_target_section() -> None:
    memory = build_memory(stack=("old",), commands=("run tests",))
    edit = SectionEdit(section_name=MemorySectionName.STACK, lines=("new",))
    updated = replace_section_lines(memory, edit)
    assert read_lines(updated, MemorySectionName.STACK) == ("new",)
    assert read_lines(updated, MemorySectionName.COMMANDS) == ("run tests",)


def test_append_adds_after_existing_lines() -> None:
    memory = build_memory(stack=("one",))
    edit = SectionEdit(section_name=MemorySectionName.STACK, lines=("two",))
    assert read_lines(append_section_lines(memory, edit), MemorySectionName.STACK) == ("one", "two")


def test_remove_drops_the_line() -> None:
    memory = build_memory(stack=("one", "two"))
    edit = SectionEdit(section_name=MemorySectionName.STACK, lines=("one",))
    assert read_lines(remove_section_lines(memory, edit), MemorySectionName.STACK) == ("two",)


def test_remove_of_missing_line_fails() -> None:
    edit = SectionEdit(section_name=MemorySectionName.STACK, lines=("ghost",))
    with pytest.raises(MemoryLineNotFoundError):
        remove_section_lines(build_memory(), edit)


def test_replace_over_section_budget_fails() -> None:
    limit = MAXIMUM_LINES_PER_SECTION[MemorySectionName.OVERVIEW]
    lines = tuple(f"line {number}" for number in range(limit + 1))
    with pytest.raises(MemorySectionOverBudgetError):
        replace_section_lines(
            build_memory(), SectionEdit(section_name=MemorySectionName.OVERVIEW, lines=lines)
        )


def test_replace_at_section_budget_passes() -> None:
    limit = MAXIMUM_LINES_PER_SECTION[MemorySectionName.OVERVIEW]
    lines = tuple(f"line {number}" for number in range(limit))
    edit = SectionEdit(section_name=MemorySectionName.OVERVIEW, lines=lines)
    assert (
        read_lines(replace_section_lines(build_memory(), edit), MemorySectionName.OVERVIEW) == lines
    )


def test_append_over_section_budget_fails() -> None:
    limit = MAXIMUM_LINES_PER_SECTION[MemorySectionName.QUESTIONS]
    memory = build_memory(questions=tuple(f"q {number}" for number in range(limit)))
    edit = SectionEdit(section_name=MemorySectionName.QUESTIONS, lines=("one more",))
    with pytest.raises(MemorySectionOverBudgetError):
        append_section_lines(memory, edit)


def test_total_budget_is_enforced_across_sections() -> None:
    full = {
        name.value: tuple(f"{name.value} {number}" for number in range(limit))
        for name, limit in MAXIMUM_LINES_PER_SECTION.items()
        if name != MemorySectionName.QUESTIONS
    }
    edit = SectionEdit(section_name=MemorySectionName.QUESTIONS, lines=("one more",))
    with pytest.raises(MemoryTotalOverBudgetError):
        append_section_lines(build_memory(**full), edit)


def test_verbatim_copy_of_a_comment_is_refused() -> None:
    body = "Please always use early returns instead of deeply nested conditionals in handlers."
    edit = SectionEdit(
        section_name=MemorySectionName.CONVENTIONS,
        lines=("Use early returns instead of deeply nested conditionals in handlers.",),
        comment_bodies=(body,),
    )
    with pytest.raises(MemoryVerbatimCopyError):
        append_section_lines(build_memory(), edit)


def test_paraphrase_of_a_comment_is_accepted() -> None:
    body = "Please always use early returns instead of deeply nested conditionals in handlers."
    edit = SectionEdit(
        section_name=MemorySectionName.CONVENTIONS,
        lines=("Prefer guard clauses over nesting.",),
        comment_bodies=(body,),
    )
    updated = append_section_lines(build_memory(), edit)
    assert read_lines(updated, MemorySectionName.CONVENTIONS) == (
        "Prefer guard clauses over nesting.",
    )


def test_short_overlap_with_a_comment_is_accepted() -> None:
    edit = SectionEdit(
        section_name=MemorySectionName.CONVENTIONS,
        lines=("Use early returns",),
        comment_bodies=("Use early returns here.",),
    )
    append_section_lines(build_memory(), edit)
