from collections.abc import Callable, Sequence
from dataclasses import replace

from pydantic import JsonValue
from pydantic_ai.messages import ModelMessage, ModelResponse, ToolCallPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from antibody.ai.engineer.schema import Submission
from antibody.ai.engineer.testing.texts import (
    SAMPLE_AGENT_AFTER,
    SAMPLE_AGENT_BEFORE,
    SAMPLE_REASONING,
    SAMPLE_SUMMARY,
)
from antibody.ai.reviewer.schema import ReviewVerdict
from antibody.ai.shared.budget.limits import REVISION_REQUEST_LIMIT
from antibody.ai.shared.clock.create import create_run_deadline
from antibody.ai.shared.clock.fake import FakeClock
from antibody.ai.shared.loop.reasons import (
    MODEL_BEHAVIOR_REASON,
    TIME_EXPIRED_REASON,
    TIME_EXPIRED_UNREVIEWED_REASON,
)
from antibody.ai.shared.loop.run import handle_case_file
from antibody.ai.shared.loop.schema import CaseRunInput, PatchDropped
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.patch.enums import GuardrailRung, PatchAction
from antibody.contracts.patch.schema import PatchFile

type Step = tuple[str, dict[str, JsonValue]]
type BuildScriptedModel = Callable[[Sequence[Step]], tuple[FunctionModel, list[list[ModelMessage]]]]
type MakeRunInput = Callable[[FunctionModel, FunctionModel, float], CaseRunInput]

RUN_MINUTES = 12
SECONDS_PER_MINUTE = 60
OUTPUT_STEP_NAME = "output"
WRITE: Step = (
    "write_harness_file",
    PatchFile(
        path="AGENTS.md", action=PatchAction.REPLACE, content="Use hints.", reason="Covers."
    ).model_dump(mode="json"),
)
SUBMISSION = Submission(
    title="Require type hints",
    summary=SAMPLE_SUMMARY,
    reasoning=SAMPLE_REASONING,
    agent_before=SAMPLE_AGENT_BEFORE,
    agent_after=SAMPLE_AGENT_AFTER,
    rung=GuardrailRung.SCOPED_INSTRUCTION,
    failure_cause=FailureCause.MISSING_CONVENTION,
    evidence_urls=("https://example.test/comment/1",),
)
SUBMIT: Step = ("submit_changes", {"submission": SUBMISSION.model_dump(mode="json")})
APPROVED: Step = (
    OUTPUT_STEP_NAME,
    ReviewVerdict(is_approved=True, reasons=("ok",)).model_dump(mode="json"),
)
REJECTED: Step = (
    OUTPUT_STEP_NAME,
    ReviewVerdict(is_approved=False, reasons=("rule is not testable",)).model_dump(mode="json"),
)


def build_run_input_with_clock(
    make_run_input: MakeRunInput, engineer: FunctionModel, reviewer: FunctionModel, clock: FakeClock
) -> CaseRunInput:
    run_input = make_run_input(engineer, reviewer, 1.0)

    return replace(run_input, deadline=create_run_deadline(clock, RUN_MINUTES))


def build_response(step: Step, info: AgentInfo) -> ModelResponse:
    tool_name, arguments = step
    name = info.output_tools[0].name if tool_name == OUTPUT_STEP_NAME else tool_name

    return ModelResponse(parts=[ToolCallPart(tool_name=name, args=arguments)])


def build_clock_advancing_model(
    steps: Sequence[Step], clock: FakeClock, advance_after_call: int
) -> tuple[FunctionModel, list[list[ModelMessage]]]:
    received: list[list[ModelMessage]] = []

    def respond(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        step = steps[min(len(received), len(steps) - 1)]
        received.append(list(messages))

        if len(received) == advance_after_call:
            clock.advance(RUN_MINUTES * SECONDS_PER_MINUTE)

        return build_response(step, info)

    return FunctionModel(respond), received


async def test_a_run_that_is_out_of_time_never_calls_the_engineer(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    clock = FakeClock()
    engineer, engineer_received = build_scripted_model([WRITE, SUBMIT])
    reviewer, _ = build_scripted_model([APPROVED])
    run_input = build_run_input_with_clock(make_run_input, engineer, reviewer, clock)
    clock.advance(RUN_MINUTES * SECONDS_PER_MINUTE)

    outcome = await handle_case_file(run_input)

    assert isinstance(outcome, PatchDropped)
    assert outcome.reasons == (TIME_EXPIRED_REASON,)
    assert engineer_received == []


async def test_a_patch_finished_after_the_deadline_is_kept_unreviewed(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    clock = FakeClock()
    engineer, _ = build_clock_advancing_model([WRITE, SUBMIT], clock, advance_after_call=2)
    reviewer, reviewer_received = build_scripted_model([APPROVED])

    outcome = await handle_case_file(
        build_run_input_with_clock(make_run_input, engineer, reviewer, clock)
    )

    assert isinstance(outcome, PatchDropped)
    assert outcome.reasons == (TIME_EXPIRED_UNREVIEWED_REASON,)
    assert outcome.unpublished_patch is not None
    assert reviewer_received == []


async def test_a_rejected_patch_is_kept_when_time_runs_out_before_the_revision(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    clock = FakeClock()
    engineer, engineer_received = build_scripted_model([WRITE, SUBMIT])
    reviewer, _ = build_clock_advancing_model([REJECTED], clock, advance_after_call=1)

    outcome = await handle_case_file(
        build_run_input_with_clock(make_run_input, engineer, reviewer, clock)
    )

    assert isinstance(outcome, PatchDropped)
    assert outcome.reasons == ("rule is not testable",)
    assert outcome.unpublished_patch is not None
    assert len(engineer_received) == 2


async def test_a_revision_pass_is_limited_to_a_smaller_number_of_requests(
    make_run_input: MakeRunInput, build_scripted_model: BuildScriptedModel
) -> None:
    requests: list[int] = []
    first_pass = [WRITE, SUBMIT]

    def respond(_messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        step_index = len(requests)
        requests.append(step_index)

        if step_index < len(first_pass):
            return build_response(first_pass[step_index], info)

        return ModelResponse(parts=[ToolCallPart(tool_name="list_harness", args={})])

    reviewer, _ = build_scripted_model([REJECTED])

    outcome = await handle_case_file(make_run_input(FunctionModel(respond), reviewer, 1.0))

    assert isinstance(outcome, PatchDropped)
    assert outcome.reasons == (MODEL_BEHAVIOR_REASON,)
    assert len(requests) == len(first_pass) + REVISION_REQUEST_LIMIT
