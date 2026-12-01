from pathlib import Path

from pydantic import SecretStr

from antibody.action.steps.publish.identity.limits import PRIVATE_KEY_MISSING_MESSAGE
from antibody.ai.memory.storage.schema import TextFileSystem


def read_private_key(file_system: TextFileSystem, path: str) -> SecretStr:
    """Read the GitHub App private key from a PEM file.

    Args:
        file_system: Where to read the file from.
        path: The path of the PEM file.

    Returns:
        The key, hidden from repr and logs.

    Raises:
        FileNotFoundError: When the file does not exist.
    """
    text = file_system.read_text(Path(path))

    if text is None:
        raise FileNotFoundError(PRIVATE_KEY_MISSING_MESSAGE)

    return SecretStr(text)
