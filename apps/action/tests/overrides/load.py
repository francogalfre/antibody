import pytest
from pydantic import ValidationError

from antibody.action.overrides.load import build_model_overrides, load_environment_overrides
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider


def test_an_empty_environment_sets_no_override() -> None:
    overrides = load_environment_overrides({})

    assert overrides.model_provider is None
    assert overrides.model_preset is None
    assert overrides.reader_model is None
    assert overrides.decision_model == "typesafe:jev-latest"


def test_the_budget_is_read_from_the_environment() -> None:
    overrides = load_environment_overrides({"ANTIBODY_BUDGET_IN_DOLLARS": "0.5"})

    assert overrides.budget_in_dollars_per_run == 0.5


def test_a_blank_budget_is_not_set() -> None:
    assert (
        load_environment_overrides({"ANTIBODY_BUDGET_IN_DOLLARS": ""}).budget_in_dollars_per_run
        is None
    )


def test_a_budget_below_the_minimum_is_rejected() -> None:
    with pytest.raises(ValidationError):
        load_environment_overrides({"ANTIBODY_BUDGET_IN_DOLLARS": "0.001"})


def test_every_variable_is_read() -> None:
    overrides = load_environment_overrides(
        {
            "ANTIBODY_MODEL_PROVIDER": "vercel_ai_gateway",
            "ANTIBODY_MODEL_PRESET": "max",
            "ANTIBODY_READER_MODEL": "vercel:anthropic/claude-haiku-5.5",
            "ANTIBODY_ENGINEER_MODEL": "vercel:anthropic/claude-opus-5.5",
            "ANTIBODY_LIGHT_ENGINEER_MODEL": "vercel:anthropic/claude-haiku-5.5",
            "ANTIBODY_REVIEWER_MODEL": "vercel:openai/gpt-6-sol",
            "ANTIBODY_DECISION_MODEL": "typesafe:jev-preview",
        }
    )

    assert overrides.model_provider is ModelProvider.VERCEL_AI_GATEWAY
    assert overrides.model_preset is ModelPreset.MAX
    assert overrides.engineer_model == "vercel:anthropic/claude-opus-5.5"
    assert overrides.light_engineer_model == "vercel:anthropic/claude-haiku-5.5"
    assert overrides.decision_model == "typesafe:jev-preview"


def test_blank_variables_count_as_not_set() -> None:
    overrides = load_environment_overrides(
        {"ANTIBODY_READER_MODEL": "", "ANTIBODY_MODEL_PRESET": "", "ANTIBODY_DECISION_MODEL": ""}
    )

    assert overrides.reader_model is None
    assert overrides.model_preset is None
    assert overrides.decision_model == "typesafe:jev-latest"


@pytest.mark.parametrize("name", ["claude-haiku", "openrouter:", ":model", "openrouter:  "])
def test_a_model_name_without_a_prefix_or_a_name_is_rejected(name: str) -> None:
    with pytest.raises(ValidationError):
        load_environment_overrides({"ANTIBODY_ENGINEER_MODEL": name})


def test_the_decision_model_must_come_from_the_decision_provider() -> None:
    with pytest.raises(ValidationError):
        load_environment_overrides({"ANTIBODY_DECISION_MODEL": "openrouter:anthropic/claude"})


def test_the_decision_model_is_used_only_when_a_decision_key_is_set() -> None:
    overrides = load_environment_overrides({})

    assert build_model_overrides(overrides, "").decision is None
    assert build_model_overrides(overrides, "placeholder").decision == "typesafe:jev-latest"


def test_the_light_engineer_override_reaches_the_role_overrides() -> None:
    overrides = load_environment_overrides(
        {"ANTIBODY_LIGHT_ENGINEER_MODEL": "openrouter:anthropic/claude-haiku-5.5"}
    )

    assert build_model_overrides(overrides, "").light_engineer == (
        "openrouter:anthropic/claude-haiku-5.5"
    )
