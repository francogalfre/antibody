import pytest

from antibody.ai.memory.file.edit import (
    append_section_lines,
    remove_section_lines,
    replace_section_lines,
)
from antibody.ai.memory.file.errors import (
    MemoryLineBreakError,
    MemoryLineHeadingError,
    MemoryLineNotFoundError,
    MemoryLineTooLongError,
    MemorySectionOverBudgetError,
    MemoryTotalOverBudgetError,
    MemoryVerbatimCopyError,
)
from antibody.ai.memory.file.limits import (
    MAXIMUM_LINE_LENGTH_IN_CHARACTERS,
    MAXIMUM_LINES_PER_SECTION,
)
from antibody.ai.memory.file.schema import SectionEdit
from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.memory.schema import MemoryFile, MemorySection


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
    edit = SectionEdit(section_name=MemorySectionName.STACK, lines=("new",), comment_bodies=())
    updated = replace_section_lines(memory, edit)
    assert read_lines(updated, MemorySectionName.STACK) == ("new",)
    assert read_lines(updated, MemorySectionName.COMMANDS) == ("run tests",)


def test_append_adds_after_existing_lines() -> None:
    memory = build_memory(stack=("one",))
    edit = SectionEdit(section_name=MemorySectionName.STACK, lines=("two",), comment_bodies=())
    assert read_lines(append_section_lines(memory, edit), MemorySectionName.STACK) == ("one", "two")


def test_remove_drops_the_line() -> None:
    memory = build_memory(stack=("one", "two"))
    edit = SectionEdit(section_name=MemorySectionName.STACK, lines=("one",), comment_bodies=())
    assert read_lines(remove_section_lines(memory, edit), MemorySectionName.STACK) == ("two",)


def test_remove_of_missing_line_fails() -> None:
    edit = SectionEdit(section_name=MemorySectionName.STACK, lines=("ghost",), comment_bodies=())

    with pytest.raises(MemoryLineNotFoundError):
        remove_section_lines(build_memory(), edit)


def test_replace_over_section_budget_fails() -> None:
    limit = MAXIMUM_LINES_PER_SECTION[MemorySectionName.OVERVIEW]
    lines = tuple(f"line {number}" for number in range(limit + 1))

    with pytest.raises(MemorySectionOverBudgetError):
        replace_section_lines(
            build_memory(),
            SectionEdit(section_name=MemorySectionName.OVERVIEW, lines=lines, comment_bodies=()),
        )


def test_replace_at_section_budget_passes() -> None:
    limit = MAXIMUM_LINES_PER_SECTION[MemorySectionName.OVERVIEW]
    lines = tuple(f"line {number}" for number in range(limit))
    edit = SectionEdit(section_name=MemorySectionName.OVERVIEW, lines=lines, comment_bodies=())
    assert (
        read_lines(replace_section_lines(build_memory(), edit), MemorySectionName.OVERVIEW) == lines
    )


def test_append_over_section_budget_fails() -> None:
    limit = MAXIMUM_LINES_PER_SECTION[MemorySectionName.QUESTIONS]
    memory = build_memory(questions=tuple(f"q {number}" for number in range(limit)))
    edit = SectionEdit(
        section_name=MemorySectionName.QUESTIONS, lines=("one more",), comment_bodies=()
    )

    with pytest.raises(MemorySectionOverBudgetError):
        append_section_lines(memory, edit)


def test_total_budget_is_enforced_across_sections() -> None:
    full = {
        name.value: tuple(f"{name.value} {number}" for number in range(limit))
        for name, limit in MAXIMUM_LINES_PER_SECTION.items()
        if name != MemorySectionName.QUESTIONS
    }
    edit = SectionEdit(
        section_name=MemorySectionName.QUESTIONS, lines=("one more",), comment_bodies=()
    )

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


def build_edit(lines: tuple[str, ...], bodies: tuple[str, ...] = ()) -> SectionEdit:
    return SectionEdit(
        section_name=MemorySectionName.CONVENTIONS, lines=lines, comment_bodies=bodies
    )


@pytest.mark.parametrize(
    ("line", "error"),
    [
        ("x\n## Decisions\n- injected", MemoryLineBreakError),
        ("x\ry", MemoryLineBreakError),
        ("## Decisions", MemoryLineHeadingError),
        ("#tag", MemoryLineHeadingError),
        ("x" * (MAXIMUM_LINE_LENGTH_IN_CHARACTERS + 1), MemoryLineTooLongError),
    ],
)
def test_malformed_lines_are_refused(line: str, error: type[ValueError]) -> None:
    with pytest.raises(error):
        append_section_lines(build_memory(), build_edit((line,)))


def test_six_word_run_is_refused() -> None:
    body = "alpha beta gamma delta epsilon zeta eta theta"

    with pytest.raises(MemoryVerbatimCopyError):
        append_section_lines(
            build_memory(), build_edit(("we say alpha beta gamma delta epsilon zeta",), (body,))
        )


def test_forty_character_run_is_refused_even_without_six_words() -> None:
    body = "internationalization-configuration-documentation-requirements"
    line = "internationalization configuration documentation"

    with pytest.raises(MemoryVerbatimCopyError):
        append_section_lines(build_memory(), build_edit((line,), (body,)))


def test_a_word_every_five_tokens_passes_when_no_run_remains() -> None:
    body = "one two three four five six seven eight nine ten eleven twelve"
    line = "one two three four five X six seven eight nine ten Y eleven twelve"
    updated = append_section_lines(build_memory(), build_edit((line,), (body,)))
    assert read_lines(updated, MemorySectionName.CONVENTIONS) == (line,)
