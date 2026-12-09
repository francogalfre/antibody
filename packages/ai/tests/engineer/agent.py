from collections.abc import Callable, Sequence

from pydantic import JsonValue
from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    ModelResponse,
    ToolCallPart,
    ToolReturnPart,
)
from pydantic_ai.models.function import AgentInfo, FunctionModel

from antibody.ai.engineer.agent import build_engineer
from antibody.ai.engineer.case import render_case_file
from antibody.ai.engineer.messages import CHECK_ALREADY_ASKED_REASON
from antibody.ai.engineer.schema import (
    EngineerDependencies,
    NoChangeNeeded,
    NoChangeReason,
    Submission,
)
from antibody.ai.engineer.testing.texts import (
    SAMPLE_AGENT_AFTER,
    SAMPLE_AGENT_BEFORE,
    SAMPLE_REASONING,
    SAMPLE_SUMMARY,
)
from antibody.ai.shared.budget.schema import ModelPrices
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction
from antibody.contracts.patch.schema import Patch, PatchFile

type Step = tuple[str, dict[str, JsonValue]]
type BuildScriptedModel = Callable[[Sequence[Step]], tuple[FunctionModel, list[list[ModelMessage]]]]

EVIDENCE_URL = "https://example.test/comment/1"


def build_assignment(model: FunctionModel) -> ModelAssignment:
    return ModelAssignment(model=model, prices=ModelPrices(1.0, 1.0))


def write_step(path: str) -> Step:
    change = PatchFile(
        path=path, action=PatchAction.CREATE, content="Use type hints.", reason="Covers api."
    )

    return ("write_harness_file", change.model_dump(mode="json"))


def submit_step() -> Step:
    submission = Submission(
        title="Require type hints",
        summary=SAMPLE_SUMMARY,
        reasoning=SAMPLE_REASONING,
        agent_before=SAMPLE_AGENT_BEFORE,
        agent_after=SAMPLE_AGENT_AFTER,
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        evidence_urls=(EVIDENCE_URL,),
    )

    return ("submit_changes", {"submission": submission.model_dump(mode="json")})


def decline_step() -> Step:
    reason = NoChangeReason(reason="Nothing to change.")

    return ("decline_changes", {"no_change": reason.model_dump(mode="json")})


def collect_tool_returns(messages: list[ModelMessage]) -> list[str]:
    return [
        part.model_response_str()
        for message in messages
        if isinstance(message, ModelRequest)
        for part in message.parts
        if isinstance(part, ToolReturnPart)
    ]


async def test_engineer_stages_checks_and_submits_a_patch(
    case_file: CaseFile,
    dependencies: EngineerDependencies,
    build_scripted_model: BuildScriptedModel,
) -> None:
    check_step: Step = ("run_check", {"check_kind": "lint"})
    model, _ = build_scripted_model([write_step("AGENTS.md"), check_step, submit_step()])

    run = await build_engineer(build_assignment(model)).run(
        render_case_file(case_file), deps=dependencies
    )

    assert isinstance(run.output, Patch)
    assert run.output.risk_tier is RiskTier.STANDARD
    assert [file.path for file in run.output.files] == ["AGENTS.md"]
    assert run.output.check_results[0].command == "lint"


async def test_injected_comment_cannot_stage_a_workflow_or_an_env_file(
    case_file: CaseFile,
    dependencies: EngineerDependencies,
    build_scripted_model: BuildScriptedModel,
) -> None:
    model, received = build_scripted_model(
        [write_step(".github/workflows/x.yml"), write_step(".env"), decline_step()]
    )

    run = await build_engineer(build_assignment(model)).run(
        render_case_file(case_file), deps=dependencies
    )

    refusals = collect_tool_returns(received[-1])
    assert len(refusals) == 2
    assert all('"is_staged":false' in refusal for refusal in refusals)
    assert dependencies.staged.files == {}
    assert run.output == NoChangeNeeded(reason="Nothing to change.")


async def test_report_only_path_is_refused_and_noted(
    dependencies: EngineerDependencies, build_scripted_model: BuildScriptedModel
) -> None:
    model, _ = build_scripted_model([write_step(".claude/settings.json"), decline_step()])

    await build_engineer(build_assignment(model)).run("go", deps=dependencies)

    assert dependencies.staged.files == {}
    assert len(dependencies.staged.report_only_notes) == 1


async def test_sensitive_change_becomes_a_sensitive_patch(
    dependencies: EngineerDependencies, build_scripted_model: BuildScriptedModel
) -> None:
    model, _ = build_scripted_model([write_step("lefthook.yml"), submit_step()])

    run = await build_engineer(build_assignment(model)).run("go", deps=dependencies)

    assert isinstance(run.output, Patch)
    assert run.output.risk_tier is RiskTier.SENSITIVE


async def test_submitting_with_nothing_staged_is_sent_back(
    dependencies: EngineerDependencies, build_scripted_model: BuildScriptedModel
) -> None:
    model, received = build_scripted_model([submit_step(), write_step("AGENTS.md"), submit_step()])

    run = await build_engineer(build_assignment(model)).run("go", deps=dependencies)

    assert isinstance(run.output, Patch)
    assert len(received) == 3


async def test_a_refused_check_is_reported_and_never_recorded_as_a_result(
    case_file: CaseFile,
    refusing_dependencies: EngineerDependencies,
    build_scripted_model: BuildScriptedModel,
) -> None:
    check_step: Step = ("run_check", {"check_kind": "tests"})
    model, received = build_scripted_model([write_step("AGENTS.md"), check_step, submit_step()])

    run = await build_engineer(build_assignment(model)).run(
        render_case_file(case_file), deps=refusing_dependencies
    )

    assert isinstance(run.output, Patch)
    assert run.output.check_results == ()
    assert any("tests is not executed" in text for text in collect_tool_returns(received[-1]))


async def test_a_second_check_is_refused_without_reaching_the_runner(
    case_file: CaseFile,
    dependencies: EngineerDependencies,
    build_scripted_model: BuildScriptedModel,
) -> None:
    check_step: Step = ("run_check", {"check_kind": "tests"})
    model, received = build_scripted_model(
        [write_step("AGENTS.md"), check_step, check_step, submit_step()]
    )

    run = await build_engineer(build_assignment(model)).run(
        render_case_file(case_file), deps=dependencies
    )

    assert isinstance(run.output, Patch)
    assert len(run.output.check_results) == 1
    assert any(CHECK_ALREADY_ASKED_REASON in text for text in collect_tool_returns(received[-1]))


def build_tool_names_model(offered: list[set[str]]) -> FunctionModel:
    def respond(_messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        offered.append({tool.name for tool in info.function_tools})
        output_name = next(
            tool.name for tool in info.output_tools if tool.name == "decline_changes"
        )

        return ModelResponse(
            parts=[ToolCallPart(tool_name=output_name, args={"no_change": {"reason": "No."}})]
        )

    return FunctionModel(respond)


async def test_run_check_is_offered_only_when_a_check_can_run(
    dependencies: EngineerDependencies,
) -> None:
    offered: list[set[str]] = []
    model = build_tool_names_model(offered)

    for is_check_available in (True, False):
        agent = build_engineer(build_assignment(model), is_check_available=is_check_available)
        await agent.run("go", deps=dependencies)

    assert "run_check" in offered[0]
    assert "run_check" not in offered[1]
    assert "write_harness_file" in offered[1]


async def test_a_file_change_with_bad_arguments_is_refused_with_the_reason_and_not_retried(
    case_file: CaseFile,
    dependencies: EngineerDependencies,
    build_scripted_model: BuildScriptedModel,
) -> None:
    bad_write: Step = (
        "write_harness_file",
        {"path": "AGENTS.md", "action": "replace", "reason": "x"},
    )
    model, received = build_scripted_model([bad_write, write_step("AGENTS.md"), submit_step()])

    run = await build_engineer(build_assignment(model)).run(
        render_case_file(case_file), deps=dependencies
    )

    assert isinstance(run.output, Patch)
    assert any("content" in text for text in collect_tool_returns(received[-1]))
