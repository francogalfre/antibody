from pathlib import Path

import pytest

from antibody.ai.memory.file.errors import MemoryFormatError
from antibody.ai.memory.file.parse import parse_memory_text
from antibody.ai.memory.file.read import read_memory_file
from antibody.ai.memory.file.render import render_memory_text
from antibody.ai.memory.file.write import write_memory_file
from antibody.ai.memory.storage.fake import InMemoryTextFileSystem
from antibody.contracts.memory.enums import MemorySectionName

REPOSITORY = Path("/repository")
SAMPLE_TEXT = """# Antibody memory

## Overview
- A GitHub Action.

## Stack
- Python 3.13
- Bun

## Rejected proposals
- Global lint rule, too noisy.

## Open questions
"""


def test_sections_are_parsed_in_fixed_order_with_missing_ones_empty() -> None:
    memory = parse_memory_text(SAMPLE_TEXT)
    assert [section.name for section in memory.sections] == list(MemorySectionName)
    assert memory.sections[1].lines == ("Python 3.13", "Bun")
    assert memory.sections[2].lines == ()


def test_short_rejected_and_questions_headings_are_accepted() -> None:
    memory = parse_memory_text("## Rejected\n- a\n## Questions\n- b\n")
    assert memory.sections[5].lines == ("a",)
    assert memory.sections[6].lines == ("b",)


def test_unknown_heading_is_rejected() -> None:
    with pytest.raises(MemoryFormatError):
        parse_memory_text("## Secrets\n- x\n")


def test_duplicate_heading_is_rejected() -> None:
    with pytest.raises(MemoryFormatError):
        parse_memory_text("## Stack\n- a\n## Stack\n- b\n")


def test_render_is_deterministic_and_round_trips() -> None:
    memory = parse_memory_text(SAMPLE_TEXT)
    rendered = render_memory_text(memory)
    assert render_memory_text(parse_memory_text(rendered)) == rendered
    assert parse_memory_text(rendered) == memory
    assert rendered.endswith("\n")
    assert not rendered.endswith("\n\n")


def test_missing_file_reads_as_empty_memory() -> None:
    memory = read_memory_file(InMemoryTextFileSystem(), REPOSITORY)
    assert all(section.lines == () for section in memory.sections)


def test_write_then_read_returns_the_same_memory() -> None:
    file_system = InMemoryTextFileSystem()
    memory = parse_memory_text(SAMPLE_TEXT)
    write_memory_file(file_system, REPOSITORY, memory)
    assert REPOSITORY / ".antibody/memory.md" in file_system.texts_by_path
    assert read_memory_file(file_system, REPOSITORY) == memory
