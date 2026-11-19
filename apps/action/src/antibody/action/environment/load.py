from collections.abc import Mapping

from antibody.action.environment.schema import StepEnvironment


def load_step_environment(environment: Mapping[str, str]) -> StepEnvironment:
    """Read the variables the workflow gives a step into a typed model."""
    return StepEnvironment.model_validate(dict(environment))
