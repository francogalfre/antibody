from pathlib import Path

from antibody.action.artifact.paths import ARTIFACT_JSON_INDENT_IN_SPACES, RUN_DIRECTORY
from antibody.contracts.base.model import ContractModel


def write_artifact(checkout_directory: Path, file_name: str, artifact: ContractModel) -> Path:
    """Write one run artifact as JSON and return its path."""
    directory = checkout_directory / RUN_DIRECTORY
    directory.mkdir(parents=True, exist_ok=True)

    path = directory / file_name
    path.write_text(
        artifact.model_dump_json(indent=ARTIFACT_JSON_INDENT_IN_SPACES) + "\n", encoding="utf-8"
    )

    return path
