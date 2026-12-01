from pathlib import Path

from antibody.ai.memory.file.defaults import MEMORY_FILE_PATH
from antibody.ai.memory.file.parse import parse_memory_text
from antibody.ai.memory.storage.schema import TextFileSystem
from antibody.contracts.memory.schema import MemoryFile


def read_memory_file(file_system: TextFileSystem, repository_directory: Path) -> MemoryFile:
    """Read .antibody/memory.md, or an empty memory when the file does not exist.

    Args:
        file_system: Where to read the text from.
        repository_directory: Root of the repository.

    Returns:
        The parsed memory file.

    Raises:
        MemoryFormatError: When the file has an unknown or duplicated section.
    """
    text = file_system.read_text(repository_directory / MEMORY_FILE_PATH)
    return parse_memory_text(text or "")
