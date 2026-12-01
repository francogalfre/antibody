from pathlib import Path

from antibody.ai.memory.state.defaults import (
    STATE_FILE_PATH,
    STATE_JSON_INDENT_IN_SPACES,
    TEMPORARY_STATE_FILE_PATH,
)
from antibody.ai.memory.storage.schema import TextFileSystem
from antibody.contracts.state.schema import StateFile


def write_state_file(
    file_system: TextFileSystem, repository_directory: Path, state: StateFile
) -> None:
    """Save .antibody/state.json atomically: write, flush to disk, then rename.

    Args:
        file_system: Where to write the text to.
        repository_directory: Root of the repository.
        state: State to store.
    """
    text = state.model_dump_json(indent=STATE_JSON_INDENT_IN_SPACES) + "\n"
    temporary_path = repository_directory / TEMPORARY_STATE_FILE_PATH
    file_system.write_text(temporary_path, text)
    file_system.sync_file(temporary_path)
    file_system.replace_path(temporary_path, repository_directory / STATE_FILE_PATH)
