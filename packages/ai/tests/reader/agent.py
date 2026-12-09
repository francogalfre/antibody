from collections.abc import Callable, Sequence

from pydantic import JsonValue
from pydantic_ai.messages import ModelMessage
from pydantic_ai.models.function import FunctionModel

from antibody.ai.reader.agent import interpret_findings
from antibody.ai.reader.limits import FINDINGS_PER_CALL_MAX_COUNT
from antibody.ai.reader.schema import FindingLabel, ReaderOutput, ReaderRequest
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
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


def build_output_step(findings: Sequence[Finding]) -> Step:
    labels = tuple(
        FindingLabel(finding_id=finding.id, interpretation=INTERPRETATION) for finding in findings
    )

    return ("output", ReaderOutput(labels=labels).model_dump(mode="json"))


def build_request(model: FunctionModel, findings: Sequence[Finding]) -> ReaderRequest:
    return ReaderRequest(
        findings=tuple(findings),
        reader=ModelAssignment(model=model, prices=ModelPrices(1.0, 1.0)),
        budget=SequentialBudget(limit_in_dollars=1.0),
    )


async def test_findings_are_labeled_in_batches_and_keep_their_order(
    make_finding: Callable[[str], Finding], build_scripted_model: BuildScriptedModel
) -> None:
    findings = [make_finding(f"finding-{number}") for number in range(12)]
    first_batch = findings[:FINDINGS_PER_CALL_MAX_COUNT]
    second_batch = findings[FINDINGS_PER_CALL_MAX_COUNT:]
    model, received = build_scripted_model(
        [build_output_step(first_batch), build_output_step(second_batch)]
    )

    labeled = await interpret_findings(build_request(model, findings))

    assert [finding.id for finding in labeled] == [finding.id for finding in findings]
    assert all(finding.interpretation == INTERPRETATION for finding in labeled)
    assert len(received) == 2


async def test_labels_for_the_wrong_findings_leave_the_batch_unlabeled_in_one_request(
    make_finding: Callable[[str], Finding], build_scripted_model: BuildScriptedModel
) -> None:
    findings = [make_finding("finding-1")]
    wrong = build_output_step([make_finding("invented")])
    model, received = build_scripted_model([wrong, build_output_step(findings)])

    labeled = await interpret_findings(build_request(model, findings))

    assert labeled[0].interpretation is None
    assert len(received) == 1


async def test_a_failing_reader_never_drops_a_finding(
    make_finding: Callable[[str], Finding], build_scripted_model: BuildScriptedModel
) -> None:
    findings = [make_finding("finding-1"), make_finding("finding-2")]
    model, _ = build_scripted_model([build_output_step([make_finding("invented")])])

    result = await interpret_findings(build_request(model, findings))

    assert result == tuple(findings)
    assert all(finding.interpretation is None for finding in result)
