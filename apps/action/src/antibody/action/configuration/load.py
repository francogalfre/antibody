from pathlib import Path

from antibody.action.configuration.parse import parse_configuration_text
from antibody.action.configuration.paths import CONFIGURATION_FILE_PATH
from antibody.ai.memory.storage.schema import TextFileSystem
from antibody.contracts.configuration.schema import AntibodyConfiguration


def load_configuration(
    file_system: TextFileSystem, checkout_directory: Path
) -> AntibodyConfiguration:
    """Load .antibody/config.yml from the checkout, or the defaults when it is missing."""
    text = file_system.read_text(checkout_directory / CONFIGURATION_FILE_PATH)

    return parse_configuration_text(text or "")
