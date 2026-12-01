from pathlib import Path

from antibody.action.artifact.paths import FINDINGS_FILE_NAME
from antibody.action.artifact.schema import CollectedFindings
from antibody.action.artifact.write import write_artifact
from antibody.action.steps.agent.inputs import load_agent_inputs
from antibody.action.steps.agent.seed.build import build_initial_memory, is_memory_empty
from antibody.action.testing.builders import NOW, REPOSITORY, build_context
from antibody.ai.memory.file.limits import MAXIMUM_LINES_PER_SECTION, MAXIMUM_TOTAL_LINES
from antibody.ai.memory.file.parse import parse_memory_text
from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.memory.schema import MemoryFile

PACKAGE_JSON = """{
  "scripts": {"lint": "oxlint apps packages", "test": "bun test", "postinstall": "secret"},
  "devDependencies": {"oxlint": "1.0.0"}
}"""


def write_checkout(directory: Path) -> None:
    (directory / "package.json").write_text(PACKAGE_JSON)

    for number in range(4):
        (directory / f"module{number}.ts").write_text("export const x = 1;\n")


def read_lines(memory: MemoryFile, name: MemorySectionName) -> tuple[str, ...]:
    return next(section.lines for section in memory.sections if section.name == name)


def test_a_new_repository_gets_overview_stack_and_commands_filled(tmp_path: Path) -> None:
    write_checkout(tmp_path)

    memory = build_initial_memory(REPOSITORY, tmp_path, ())

    assert f"Repository {REPOSITORY}." in read_lines(memory, MemorySectionName.OVERVIEW)
    assert "Language: typescript." in read_lines(memory, MemorySectionName.STACK)
    assert any("oxlint" in line for line in read_lines(memory, MemorySectionName.STACK))
    assert read_lines(memory, MemorySectionName.COMMANDS) == (
        "`lint` runs `oxlint apps packages` (package.json script).",
        "`test` runs `bun test` (package.json script).",
    )


def test_the_judgment_sections_start_empty(tmp_path: Path) -> None:
    write_checkout(tmp_path)

    memory = build_initial_memory(REPOSITORY, tmp_path, ())

    for name in (
        MemorySectionName.CONVENTIONS,
        MemorySectionName.DECISIONS,
        MemorySectionName.REJECTED,
        MemorySectionName.QUESTIONS,
    ):
        assert read_lines(memory, name) == ()


def test_the_initial_memory_stays_within_every_budget(tmp_path: Path) -> None:
    scripts = ", ".join(f'"{name}": "{"x" * 300}"' for name in ("dev", "build", "lint", "test"))
    (tmp_path / "package.json").write_text(f'{{"scripts": {{{scripts}}}}}')

    memory = build_initial_memory(REPOSITORY, tmp_path, ())

    assert sum(len(section.lines) for section in memory.sections) <= MAXIMUM_TOTAL_LINES
    assert all(
        len(section.lines) <= MAXIMUM_LINES_PER_SECTION[section.name] for section in memory.sections
    )
    assert all(len(line) <= 200 for section in memory.sections for line in section.lines)


def test_a_checkout_without_a_manifest_still_gets_an_overview(tmp_path: Path) -> None:
    memory = build_initial_memory(REPOSITORY, tmp_path, ())

    assert read_lines(memory, MemorySectionName.COMMANDS) == ()
    assert not is_memory_empty(memory)


def test_memory_with_no_lines_is_empty() -> None:
    assert is_memory_empty(parse_memory_text("## Overview\n\n## Stack\n"))
    assert not is_memory_empty(parse_memory_text("## Overview\n\n- A shop.\n"))


def write_findings(directory: Path) -> None:
    collected = CollectedFindings(
        collected_until=NOW, window_start=NOW, findings=(), open_pull_request_count=0
    )
    write_artifact(directory, FINDINGS_FILE_NAME, collected)


def test_the_agent_inputs_seed_the_memory_when_the_repository_has_none(tmp_path: Path) -> None:
    write_checkout(tmp_path)
    write_findings(tmp_path)

    inputs = load_agent_inputs(build_context(tmp_path))

    assert is_memory_empty(inputs.stored_memory)
    assert read_lines(inputs.memory, MemorySectionName.COMMANDS)


def test_an_existing_memory_is_never_replaced_by_the_seed(tmp_path: Path) -> None:
    write_checkout(tmp_path)
    write_findings(tmp_path)
    (tmp_path / ".antibody").mkdir(exist_ok=True)
    (tmp_path / ".antibody" / "memory.md").write_text("## Overview\n\n- Hand written.\n")

    inputs = load_agent_inputs(build_context(tmp_path))

    assert inputs.memory == inputs.stored_memory
    assert read_lines(inputs.memory, MemorySectionName.OVERVIEW) == ("Hand written.",)
