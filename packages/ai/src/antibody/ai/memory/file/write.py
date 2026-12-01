from pathlib import Path

from antibody.ai.memory.file.defaults import MEMORY_FILE_PATH
from antibody.ai.memory.file.render import render_memory_text
from antibody.ai.memory.storage.schema import TextFileSystem
from antibody.contracts.memory.schema import MemoryFile


def write_memory_file(
    file_system: TextFileSystem, repository_directory: Path, memory: MemoryFile
) -> None:
    """Write the memory file to .antibody/memory.md.

    Args:
        file_system: Where to write the text to.
        repository_directory: Root of the repository.
        memory: Memory file to store.
    """
    file_system.write_text(repository_directory / MEMORY_FILE_PATH, render_memory_text(memory))
