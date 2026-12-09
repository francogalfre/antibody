import json
from collections.abc import Mapping

import pytest

from antibody.action.overrides.exceptions import ModelPlanError
from antibody.action.overrides.plans import resolve_model_plans, select_model_plan
from antibody.ai.shared.models.plans import DEFAULT_MODEL_PLANS
from antibody.contracts.configuration.enums import ModelProvider

CUSTOM_PLAN = {
    "reader": "qwen/qwen3.8-flash",
    "engineer": "z-ai/glm-5.3",
    "reviewer": "deepseek/deepseek-v4.1-flash",
    "rough_cost_per_run_in_dollars": 0.3,
}


def encode_plans(plans: Mapping[str, Mapping[str, object]]) -> str:
    return json.dumps(plans)


def test_the_built_in_plans_are_used_when_the_variable_is_not_set() -> None:
    plans = resolve_model_plans(ModelProvider.OPENROUTER, None)

    assert plans is DEFAULT_MODEL_PLANS


def test_environment_plans_replace_the_built_in_plans() -> None:
    plans = resolve_model_plans(ModelProvider.OPENROUTER, encode_plans({"economy": CUSTOM_PLAN}))

    assert set(plans) == {"economy"}
    assert plans["economy"].reviewer == "deepseek/deepseek-v4.1-flash"


def test_a_plan_with_a_new_name_can_be_selected() -> None:
    plans = resolve_model_plans(ModelProvider.OPENROUTER, encode_plans({"fast": CUSTOM_PLAN}))

    assert select_model_plan(plans, "fast").engineer == "z-ai/glm-5.3"


def test_a_plan_missing_a_role_fails_with_the_plan_and_the_role_named() -> None:
    incomplete = {key: value for key, value in CUSTOM_PLAN.items() if key != "reviewer"}

    with pytest.raises(ModelPlanError, match=r"economy\.reviewer"):
        resolve_model_plans(ModelProvider.OPENROUTER, encode_plans({"economy": incomplete}))


def test_a_model_id_without_a_vendor_fails() -> None:
    plan = {**CUSTOM_PLAN, "engineer": "glm-5.3"}

    with pytest.raises(ModelPlanError, match=r"economy\.engineer"):
        resolve_model_plans(ModelProvider.OPENROUTER, encode_plans({"economy": plan}))


def test_a_model_without_a_price_fails_before_the_run() -> None:
    plan = {**CUSTOM_PLAN, "reader": "anthropic/unknown-model"}

    with pytest.raises(ModelPlanError, match="has no price"):
        resolve_model_plans(ModelProvider.OPENROUTER, encode_plans({"economy": plan}))


def test_a_reviewer_from_the_engineer_family_fails() -> None:
    plan = {**CUSTOM_PLAN, "reviewer": "z-ai/glm-5.3"}

    with pytest.raises(ModelPlanError, match="same model family"):
        resolve_model_plans(ModelProvider.OPENROUTER, encode_plans({"economy": plan}))


def test_invalid_json_fails_with_a_clear_message() -> None:
    with pytest.raises(ModelPlanError, match="ANTIBODY_MODEL_PLANS is invalid"):
        resolve_model_plans(ModelProvider.OPENROUTER, "{not json")


def test_selecting_an_undefined_plan_names_the_defined_plans() -> None:
    with pytest.raises(ModelPlanError, match="Defined plans: balanced, economy, max"):
        select_model_plan(DEFAULT_MODEL_PLANS, "ultra")
