from pathlib import Path

from antibody.action.artifact.paths import RUN_DIRECTORY
from antibody.contracts.base.model import ContractModel


def read_artifact[ModelT: ContractModel](
    checkout_directory: Path, file_name: str, model: type[ModelT]
) -> ModelT:
    """Read one run artifact and validate it into its model."""
    text = (checkout_directory / RUN_DIRECTORY / file_name).read_text(encoding="utf-8")

    return model.model_validate_json(text)


def read_optional_artifact[ModelT: ContractModel](
    checkout_directory: Path, file_name: str, model: type[ModelT]
) -> ModelT | None:
    """Read one run artifact, or None when the job that writes it did not run."""
    path = checkout_directory / RUN_DIRECTORY / file_name

    if not path.is_file():
        return None

    return read_artifact(checkout_directory, file_name, model)
