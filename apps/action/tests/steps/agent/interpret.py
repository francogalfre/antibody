from pydantic_ai.models import override_allow_model_requests

from antibody.action.steps.agent.interpret import interpret_pending_findings
from antibody.action.testing.builders import build_finding
from antibody.action.testing.model import ScriptedRole, label_every_finding
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
from antibody.ai.shared.models.schema import ModelAssignment


async def test_complete_findings_never_reach_the_reader() -> None:
    script = ScriptedRole(label_every_finding)
    reader = ModelAssignment(model=script.build(), prices=ModelPrices(1.0, 1.0))
    findings = (build_finding("f1", 1), build_finding("f2", 2))

    with override_allow_model_requests(allow_model_requests=False):
        result = await interpret_pending_findings(findings, reader, SequentialBudget(1.0))

    assert result == findings
    assert script.call_count == 0


async def test_only_the_findings_without_a_problem_are_sent_and_order_is_kept() -> None:
    script = ScriptedRole(label_every_finding)
    reader = ModelAssignment(model=script.build(), prices=ModelPrices(1.0, 1.0))
    bare = build_finding("f2", 2).model_copy(update={"interpretation": None})
    findings = (build_finding("f1", 1), bare, build_finding("f3", 3))

    with override_allow_model_requests(allow_model_requests=False):
        result = await interpret_pending_findings(findings, reader, SequentialBudget(1.0))

    assert [item.id for item in result] == ["f1", "f2", "f3"]
    assert result[0] == findings[0]
    assert result[1].interpretation is not None
    assert script.call_count == 1
    assert 'id="f2"' in script.prompts[0]
    assert 'id="f1"' not in script.prompts[0]


async def test_no_findings_means_no_call() -> None:
    script = ScriptedRole(label_every_finding)
    reader = ModelAssignment(model=script.build(), prices=ModelPrices(1.0, 1.0))

    result = await interpret_pending_findings((), reader, SequentialBudget(1.0))

    assert result == ()
    assert script.call_count == 0
