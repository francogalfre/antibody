from antibody.action.artifact.paths import PATCH_FILE_NAME, TRIAL_FILE_NAME
from antibody.action.artifact.read import read_artifact
from antibody.action.artifact.schema import PatchBundle, TrialBundle
from antibody.action.artifact.write import write_artifact
from antibody.action.configuration.load import load_configuration
from antibody.action.oidc.schema import HttpTransport
from antibody.action.steps.schema import StepContext
from antibody.action.steps.trial.selected import run_selected_trial


async def run_trial_step(context: StepContext, transport: HttpTransport) -> TrialBundle:
    """Run the optional trial for the best patch and write its result. This step cannot write."""
    configuration = load_configuration(context.file_system, context.checkout_directory)
    patch_bundle = read_artifact(context.checkout_directory, PATCH_FILE_NAME, PatchBundle)

    results = ()

    if configuration.is_trial_enabled:
        results = await run_selected_trial(context, transport, configuration, patch_bundle.report)

    trial_bundle = TrialBundle(results=results)
    write_artifact(context.checkout_directory, TRIAL_FILE_NAME, trial_bundle)

    return trial_bundle
