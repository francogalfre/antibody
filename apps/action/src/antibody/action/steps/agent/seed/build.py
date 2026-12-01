from itertools import islice
from pathlib import Path

from antibody.action.steps.agent.limits import MAXIMUM_REPOSITORY_PATHS
from antibody.action.steps.agent.seed.lines import build_overview_lines, build_stack_lines
from antibody.action.steps.agent.seed.scripts import build_command_lines
from antibody.ai.memory.file.limits import MAXIMUM_LINES_PER_SECTION
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.memory.enums import MemorySectionName
from antibody.contracts.memory.schema import MemoryFile, MemorySection
from antibody.harness.detect.tools import detect_tools
from antibody.harness.inventory.walk import list_relative_file_paths
from antibody.harness.language.detect import detect_languages_from_paths


def is_memory_empty(memory: MemoryFile) -> bool:
    """Tell whether no section of a memory file holds a line.

    Args:
        memory: A parsed memory file.

    Returns:
        True for a repository that has no memory yet.
    """
    return not any(section.lines for section in memory.sections)


def build_initial_memory(
    repository: str, checkout_directory: Path, harness_files: tuple[HarnessFile, ...]
) -> MemoryFile:
    """Build the first memory of a repository from what the checkout shows, with no model.

    Args:
        repository: The `owner/name` of the repository.
        checkout_directory: Directory the repository is checked out in.
        harness_files: The harness files found in the checkout.

    Returns:
        A memory with Overview, Stack and Commands filled and every other section empty.
    """
    paths = tuple(islice(list_relative_file_paths(checkout_directory), MAXIMUM_REPOSITORY_PATHS))
    languages = detect_languages_from_paths(paths)

    filled = {
        MemorySectionName.OVERVIEW: build_overview_lines(repository, languages, harness_files),
        MemorySectionName.STACK: build_stack_lines(languages, detect_tools(checkout_directory)),
        MemorySectionName.COMMANDS: build_command_lines(checkout_directory),
    }

    return MemoryFile(
        sections=tuple(
            MemorySection(name=name, lines=filled.get(name, ())[: MAXIMUM_LINES_PER_SECTION[name]])
            for name in MemorySectionName
        )
    )
