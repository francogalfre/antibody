from collections.abc import MutableMapping
from pathlib import Path

from antibody.action.dotenv.parse import parse_dotenv_text
from antibody.action.dotenv.syntax import DOTENV_FILE_NAME


def load_dotenv_file(directory: Path, environment: MutableMapping[str, str]) -> None:
    """Copy the variables of a .env file into an environment, when the file exists.

    Variables that are already set win over the file. Only local commands call this. The
    Action never loads files, it reads the environment the workflow gives each step.

    Args:
        directory: The folder that may hold the .env file, usually the current directory.
        environment: The environment to fill, usually the process environment.
    """
    path = directory / DOTENV_FILE_NAME

    if not path.is_file():
        return

    for name, value in parse_dotenv_text(path.read_text(encoding="utf-8")).items():
        environment.setdefault(name, value)
