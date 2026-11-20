from antibody.action.environment.schema import StepEnvironment
from antibody.action.steps.trial.errors import DecisionKeyPresentError


def ensure_no_decision_key(environment: StepEnvironment) -> None:
    """Refuse to run the coding agent in a step that also holds the decision key.

    Args:
        environment: The variables the workflow gave the trial step.

    Raises:
        DecisionKeyPresentError: When ANTIBODY_DECISION_KEY is set. Only the judge step gets it.
    """
    if environment.decision_key.get_secret_value():
        raise DecisionKeyPresentError
