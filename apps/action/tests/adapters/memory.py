from antibody.action.adapters.memory import RunMemoryStore
from antibody.ai.memory.file.parse import parse_memory_text
from antibody.contracts.memory.enums import MemorySectionName

COMMENT = "Please never use the any type anywhere in the api package again"


def build_store() -> RunMemoryStore:
    memory = parse_memory_text("## Conventions\n\n- Use named exports.\n")

    return RunMemoryStore(memory, (COMMENT,))


def test_existing_section_is_read() -> None:
    lines = build_store().read_section(MemorySectionName.CONVENTIONS)

    assert lines == ("Use named exports.",)


def test_missing_section_is_empty() -> None:
    assert build_store().read_section(MemorySectionName.STACK) == ()


def test_revision_returns_the_whole_file() -> None:
    revision = build_store().revise_section(
        MemorySectionName.CONVENTIONS, ("Prefer small modules.",)
    )

    assert revision.refusal_reason is None
    assert revision.content is not None
    assert "Prefer small modules." in revision.content


def test_a_copied_comment_is_refused() -> None:
    revision = build_store().revise_section(MemorySectionName.CONVENTIONS, (COMMENT,))

    assert revision.content is None
    assert revision.refusal_reason
