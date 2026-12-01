from collections.abc import Callable, Sequence

import pytest
from pydantic import JsonValue
from pydantic_ai.messages import ModelMessage
from pydantic_ai.models.function import FunctionModel

from antibody.ai.reader.agent import interpret_findings
from antibody.ai.reader.schema import FindingLabel, ReaderOutput, ReaderRequest
from antibody.ai.shared.budget.exceptions import BudgetExhaustedError
from antibody.ai.shared.budget.limits import REQUEST_LIMIT_PER_ROLE
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
from antibody.ai.shared.models.enums import AgentRole
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.finding.enums import Severity
from antibody.contracts.finding.schema import Finding, Interpretation
from antibody.contracts.harness.enums import HarnessLayer

type Step = tuple[str, dict[str, JsonValue]]
type BuildScriptedModel = Callable[[Sequence[Step]], tuple[FunctionModel, list[list[ModelMessage]]]]

INTERPRETATION = Interpretation(
    problem="Missing type hints.",
    severity=Severity.MEDIUM,
    suggested_layer=HarnessLayer.LINT_AND_FORMAT,
)


EMPTY_LABELS_STEP: Step = ("output", {"labels": []})


def build_labels_step(findings: Sequence[Finding]) -> Step:
    labels = tuple(
        FindingLabel(finding_id=finding.id, interpretation=INTERPRETATION) for finding in findings
    )

    return ("output", ReaderOutput(labels=labels).model_dump(mode="json"))


def build_request(
    model: FunctionModel, findings: Sequence[Finding], limit_in_dollars: float
) -> ReaderRequest:
    return ReaderRequest(
        findings=tuple(findings),
        reader=ModelAssignment(model=model, prices=ModelPrices(1000.0, 1000.0)),
        budget=SequentialBudget(limit_in_dollars=limit_in_dollars),
    )


async def test_every_request_is_charged_to_the_ledger_of_its_role(
    make_finding: Callable[[str], Finding], build_scripted_model: BuildScriptedModel
) -> None:
    findings = [make_finding("finding-1")]
    model, _ = build_scripted_model([build_labels_step(findings)])
    request = build_request(model, findings, limit_in_dollars=1000.0)

    await interpret_findings(request)

    spend = request.budget.spend_by_role[AgentRole.READER]
    assert spend.request_count == 1
    assert spend.input_tokens > 0
    assert spend.cost_in_dollars == pytest.approx(request.budget.spent_in_dollars)


async def test_a_request_that_uses_the_last_dollars_stops_the_run(
    make_finding: Callable[[str], Finding], build_scripted_model: BuildScriptedModel
) -> None:
    findings = [make_finding("finding-1")]
    model, _ = build_scripted_model([build_labels_step(findings)])
    request = build_request(model, findings, limit_in_dollars=0.000001)

    with pytest.raises(BudgetExhaustedError):
        await interpret_findings(request)

    assert request.budget.spent_in_dollars > request.budget.limit_in_dollars


async def test_the_request_limit_of_a_role_ends_a_looping_call(
    make_finding: Callable[[str], Finding], build_scripted_model: BuildScriptedModel
) -> None:
    findings = [make_finding("finding-1")]
    model, received = build_scripted_model([EMPTY_LABELS_STEP] * 6)
    request = build_request(model, findings, limit_in_dollars=1000.0)

    await interpret_findings(request)

    assert len(received) <= REQUEST_LIMIT_PER_ROLE[AgentRole.READER]
