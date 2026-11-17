from pathlib import Path

from antibody.contracts.memory.schema import MemoryFile
from antibody.memory.file.defaults import MEMORY_FILE_PATH
from antibody.memory.file.render import render_memory_text
from antibody.memory.storage.schema import TextFileSystem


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
