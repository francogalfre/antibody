from pathlib import Path

from antibody.ai.memory.state.defaults import STATE_FILE_PATH
from antibody.ai.memory.storage.schema import TextFileSystem
from antibody.contracts.state.schema import StateFile


def read_state_file(file_system: TextFileSystem, repository_directory: Path) -> StateFile:
    """Read .antibody/state.json, or an empty state when the file does not exist.

    Args:
        file_system: Where to read the text from.
        repository_directory: Root of the repository.

    Returns:
        The state file.

    Raises:
        pydantic.ValidationError: When the file is not a valid state file.
    """
    text = file_system.read_text(repository_directory / STATE_FILE_PATH)

    if text is None:
        return StateFile()

    return StateFile.model_validate_json(text)
