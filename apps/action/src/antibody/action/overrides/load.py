from collections.abc import Mapping

from antibody.action.overrides.schema import EnvironmentOverrides
from antibody.ai.shared.models.schema import ModelOverrides


def load_environment_overrides(environment: Mapping[str, str]) -> EnvironmentOverrides:
    """Read the optional model variables from an injected environment.

    Args:
        environment: The step environment, or the process environment of a local command.

    Returns:
        The validated overrides. Nothing is read from files or from os.environ here.

    Raises:
        ValidationError: When a model name or the provider or preset value is not valid.
    """
    return EnvironmentOverrides.model_validate(dict(environment))


def build_model_overrides(overrides: EnvironmentOverrides, decision_key: str) -> ModelOverrides:
    """Turn the environment overrides into the role overrides of the AI package.

    Args:
        overrides: The validated environment overrides.
        decision_key: The decision key from the step environment, empty when not set.

    Returns:
        The role model names, with the decision model only when a decision key is set.
    """
    return ModelOverrides(
        reader=overrides.reader_model,
        engineer=overrides.engineer_model,
        light_engineer=overrides.light_engineer_model,
        reviewer=overrides.reviewer_model,
        decision=overrides.decision_model if decision_key else None,
    )
