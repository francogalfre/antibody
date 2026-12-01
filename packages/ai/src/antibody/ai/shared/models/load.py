from pathlib import Path

from antibody.ai.shared.models.providers import PRESET_FILE_NAME
from antibody.ai.shared.models.schema import PresetFile

PRESET_DIRECTORY = Path(__file__).parent


def load_preset_file() -> PresetFile:
    """Read and validate the versioned presets file.

    Returns:
        The presets of every provider.
    """
    text = (PRESET_DIRECTORY / PRESET_FILE_NAME).read_text(encoding="utf-8")

    return PresetFile.model_validate_json(text)
