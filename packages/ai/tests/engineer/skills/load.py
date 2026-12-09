from pydantic_ai.models.test import TestModel

from antibody.ai.engineer.agent import build_engineer
from antibody.ai.engineer.skills.load import load_skill_capabilities
from antibody.ai.shared.budget.schema import ModelPrices
from antibody.ai.shared.models.schema import ModelAssignment

EXPECTED_SKILLS = {"harness", "analyze", "lint", "hooks", "skill", "tools", "prune", "pullrequest"}


def test_every_playbook_is_a_deferred_capability_with_content() -> None:
    capabilities = load_skill_capabilities()

    assert {capability.id for capability in capabilities} == EXPECTED_SKILLS
    assert all(capability.defer_loading for capability in capabilities)
    assert all(capability.description for capability in capabilities)


def test_no_playbook_mentions_a_third_party_registry() -> None:
    names = {capability.id for capability in load_skill_capabilities()}

    assert "search_skills" not in names
    assert "skills.sh" not in " ".join(
        str(capability.description) for capability in load_skill_capabilities()
    )


def test_engineer_agent_is_built_with_the_playbooks() -> None:
    agent = build_engineer(ModelAssignment(model=TestModel(), prices=ModelPrices(1.0, 1.0)))

    assert agent.name == "antibody_engineer"
