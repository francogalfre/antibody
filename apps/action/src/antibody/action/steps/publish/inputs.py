from dataclasses import dataclass

from antibody.action.artifact.paths import PATCH_FILE_NAME, TRIAL_FILE_NAME
from antibody.action.artifact.read import read_artifact, read_optional_artifact
from antibody.action.artifact.schema import PatchBundle, TrialBundle
from antibody.action.configuration.load import load_configuration
from antibody.action.steps.schema import StepContext
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.state.schema import StateFile
from antibody.contracts.trial.schema import TrialResult
from antibody.memory.state.read import read_state_file


@dataclass(frozen=True)
class PublishInputs:
    configuration: AntibodyConfiguration
    bundle: PatchBundle
    trials: tuple[TrialResult, ...]
    state: StateFile


def load_publish_inputs(context: StepContext) -> PublishInputs:
    """Read the patch artifact, the optional trial artifact and the repository state."""
    directory = context.checkout_directory
    trial_bundle = read_optional_artifact(directory, TRIAL_FILE_NAME, TrialBundle)

    return PublishInputs(
        configuration=load_configuration(context.file_system, directory),
        bundle=read_artifact(directory, PATCH_FILE_NAME, PatchBundle),
        trials=() if trial_bundle is None else trial_bundle.results,
        state=read_state_file(context.file_system, directory),
    )
