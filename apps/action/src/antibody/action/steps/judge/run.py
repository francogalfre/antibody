import sys

from antibody.action.artifact.paths import TRIAL_FILE_NAME
from antibody.action.artifact.read import read_optional_artifact
from antibody.action.artifact.schema import TrialBundle
from antibody.action.artifact.write import write_artifact
from antibody.action.configuration.load import load_configuration
from antibody.action.overrides.load import load_environment_overrides
from antibody.action.steps.agent.key import export_decision_key
from antibody.action.steps.agent.mask import mask_secret
from antibody.action.steps.judge.rejudge import rejudge_bundle
from antibody.action.steps.schema import StepContext
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.models.select import build_model_assignment


async def run_judge_step(context: StepContext) -> TrialBundle | None:
    """Decide the trial runs no check could decide, with the decision model, and rewrite the counts.

    This step holds the decision key and no coding agent token. It runs no repository code
    and writes no text of a model: every explanation is a fixed sentence. Without the key,
    or without undetermined runs, the trial artifact is left as it is.

    Args:
        context: The step context.

    Returns:
        The trial artifact, or None when the trial step wrote none.
    """
    directory = context.checkout_directory
    bundle = read_optional_artifact(directory, TRIAL_FILE_NAME, TrialBundle)
    decision_key = context.environment.decision_key.get_secret_value()

    if bundle is None or not bundle.undetermined_runs or not decision_key:
        return bundle

    mask_secret(decision_key, sys.stdout, context.process_environment)
    export_decision_key(decision_key, context.process_environment)

    overrides = load_environment_overrides(context.process_environment)
    decision = build_model_assignment(overrides.decision_model, None)
    configuration = load_configuration(context.file_system, directory)
    budget = SequentialBudget(limit_in_dollars=configuration.budget_in_dollars_per_run)

    judged = await rejudge_bundle(bundle, decision, budget)
    write_artifact(directory, TRIAL_FILE_NAME, judged)

    return judged
