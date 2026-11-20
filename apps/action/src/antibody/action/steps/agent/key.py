from collections.abc import MutableMapping

from antibody.action.steps.agent.limits import DECISION_KEY_VARIABLE, MODEL_KEY_VARIABLES
from antibody.contracts.configuration.enums import ModelProvider


def export_model_key(
    provider: ModelProvider, key: str, process_environment: MutableMapping[str, str]
) -> None:
    """Put the model key where Pydantic AI reads it for the chosen provider."""
    process_environment[MODEL_KEY_VARIABLES[provider]] = key


def export_decision_key(key: str, process_environment: MutableMapping[str, str]) -> None:
    """Put the decision key where Pydantic AI reads it for the TypeSafe provider."""
    process_environment[DECISION_KEY_VARIABLE] = key
