from antibody.action.artifact.paths import PATCH_FILE_NAME, TRIAL_FILE_NAME
from antibody.action.artifact.read import read_artifact, read_optional_artifact
from antibody.action.artifact.schema import PatchBundle, TrialBundle
from antibody.action.configuration.load import load_configuration
from antibody.action.steps.publish.feedback import build_feedback_url
from antibody.action.steps.publish.schema import PublishInputs
from antibody.action.steps.schema import StepContext
from antibody.contracts.state.schema import StateFile


def load_publish_inputs(context: StepContext, state: StateFile) -> PublishInputs:
    """Read the patch artifact and the optional trial artifact, next to the stored state."""
    directory = context.checkout_directory
    trial_bundle = read_optional_artifact(directory, TRIAL_FILE_NAME, TrialBundle)

    return PublishInputs(
        configuration=load_configuration(context.file_system, directory),
        bundle=read_artifact(directory, PATCH_FILE_NAME, PatchBundle),
        trials=() if trial_bundle is None else trial_bundle.results,
        trial_notes=() if trial_bundle is None else trial_bundle.notes,
        state=state,
        feedback_url=build_feedback_url(
            context.environment.api_url, context.environment.repository
        ),
    )
