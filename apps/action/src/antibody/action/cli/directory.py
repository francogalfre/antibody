from pathlib import Path

from antibody.action.environment.schema import StepEnvironment

DRY_RUN_DIRECTORY_SUFFIX = "-antibody-dryrun"


def build_default_output_directory(environment: StepEnvironment) -> Path:
    """Pick the folder next to the checkout where a dry run saves its pull requests."""
    repository_name = environment.repository.rsplit("/", maxsplit=1)[-1]

    return environment.workspace_directory.resolve().parent / (
        repository_name + DRY_RUN_DIRECTORY_SUFFIX
    )
