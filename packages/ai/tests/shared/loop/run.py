from collections.abc import Callable, Sequence
from dataclasses import replace

from pydantic import JsonValue
from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    ModelResponse,
    ToolCallPart,
    UserPromptPart,
)
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.models.test import TestModel

from antibody.ai.engineer.limits import TOOL_CALLS_PER_RESPONSE_MAX_COUNT, TOOL_RETRIES_MAX_COUNT
from antibody.ai.engineer.schema import NoChangeReason, Submission
from antibody.ai.engineer.testing.texts import (
    SAMPLE_AGENT_AFTER,
    SAMPLE_AGENT_BEFORE,
    SAMPLE_REASONING,
    SAMPLE_SUMMARY,
)
from antibody.ai.reviewer.messages import REVIEW_RETRY_NUDGE
from antibody.ai.reviewer.schema import ReviewVerdict
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.cause.messages import IGNORED_INSTRUCTION_REASON
from antibody.ai.shared.loop.limits import MAXIMUM_REVISIONS_PER_CASE
from antibody.ai.shared.loop.reasons import (
    BUDGET_BEFORE_REVIEW_REASON,
    FORBIDDEN_PATH_DROP_REASON,
    MODEL_BEHAVIOR_REASON,
)
from antibody.ai.shared.loop.run import handle_case_file
from antibody.ai.shared.loop.schema import BudgetExceeded, CaseRunInput, PatchDropped, PatchReady
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction
from antibody.contracts.patch.schema import PatchFile

type Step = tuple[str, dict[str, JsonValue]]
type BuildScriptedModel = Callable[[Sequence[Step]], tuple[FunctionModel, list[list[ModelMessage]]]]
type MakeRunInput = Callable[
    [FunctionModel | TestModel, FunctionModel | TestModel, float], CaseRunInput
]

APPROVED: Step = (
    "output",
    ReviewVerdict(is_approved=True, reasons=("ok",)).model_dump(mode="json"),
)
REJECTED: Step = (
    "output",
    ReviewVerdict(is_approved=False, reasons=("rule is not testable",)).model_dump(mode="json"),
)


def write_step(path: str = "AGENTS.md", content: str = "Use hints.") -> Step:
    change = PatchFile(path=path, action=PatchAction.CREATE, content=content, reason="Covers api.")

    return ("write_harness_file", change.model_dump(mode="json"))


def submit_step(
    title: str = "Require type hints",
    rung: GuardrailRung = GuardrailRung.SCOPED_INSTRUCTION,
    failure_cause: FailureCause = FailureCause.MISSING_CONVENTION,
) -> Step:
    submission = Submission(
        title=title,
        summary=SAMPLE_SUMMARY,
        reasoning=SAMPLE_REASONING,
        agent_before=SAMPLE_AGENT_BEFORE,
        agent_after=SAMPLE_AGENT_AFTER,
        rung=rung,
        failure_cause=failure_cause,
        evidence_urls=("https://example.test/comment/1",),
    )

    return ("submit_changes", {"submission": submission.model_dump(mode="json")})


def decline_step() -> Step:
    reason = NoChangeReason(reason="rule already exists")

    return ("decline_changes", {"no_change": reason.model_dump(mode="json")})


class ForbiddingAfterStagingPolicy:
    def __init__(self) -> None:
        self.paths_checked: list[str] = []

    def classify_path(self, path: str) -> RiskTier:
        """Allow the first path check, which is the staging, and forbid every later one."""
        self.paths_checked.append(path)

        return RiskTier.STANDARD if len(self.paths_checked) == 1 else RiskTier.NEVER

    def find_content_refusal(self, _path: str, _proposed_text: str | None) -> str | None:
        """Accept every content."""
        return None


def collect_user_prompts(messages: list[ModelMessage]) -> list[str]:
    return [
        part.content
        for message in messages
        if isinstance(message, ModelRequest)
        for part in message.parts
        if isinstance(part, UserPromptPart) and isinstance(part.content, str)
    ]


async def test_approved_patch_is_ready(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, _ = build_scripted_model([write_step(), submit_step()])
    reviewer, _ = build_scripted_model([APPROVED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert isinstance(outcome, PatchReady)
    assert outcome.patch.files[0].path == "AGENTS.md"


async def test_no_change_skips_the_critic(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, _ = build_scripted_model([decline_step()])
    reviewer, reviewer_received = build_scripted_model([APPROVED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert outcome.model_dump() == {"reason": "rule already exists"}
    assert reviewer_received == []


async def test_rejected_patch_is_revised_then_approved(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, engineer_received = build_scripted_model(
        [write_step(), submit_step("First"), submit_step("Second")]
    )
    reviewer, _ = build_scripted_model([REJECTED, APPROVED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert isinstance(outcome, PatchReady)
    assert any(
        "rule is not testable" in prompt for prompt in collect_user_prompts(engineer_received[-1])
    )


async def test_loop_stops_after_three_revisions(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    titles = ["One", "Two", "Three", "Four", "Five"]
    engineer, _ = build_scripted_model([write_step(), *[submit_step(title) for title in titles]])
    reviewer, reviewer_received = build_scripted_model([REJECTED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert isinstance(outcome, PatchDropped)
    assert outcome.reasons == ("rule is not testable",)
    assert outcome.unpublished_patch is not None
    assert len(reviewer_received) == MAXIMUM_REVISIONS_PER_CASE + 1


async def test_loop_stops_when_a_revision_repeats_the_proposal(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, _ = build_scripted_model([write_step(), submit_step(), submit_step()])
    reviewer, reviewer_received = build_scripted_model([REJECTED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert isinstance(outcome, PatchDropped)
    assert outcome.reasons == ("rule is not testable",)
    assert outcome.unpublished_patch is not None
    assert len(reviewer_received) == 1


async def test_a_rung_that_contradicts_the_failure_cause_is_sent_back_before_the_reviewer(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    ignored = FailureCause.IGNORED_INSTRUCTION
    engineer, engineer_received = build_scripted_model(
        [
            write_step(),
            submit_step("Prose", GuardrailRung.SCOPED_INSTRUCTION, ignored),
            submit_step("Check", GuardrailRung.VERIFICATION, ignored),
        ]
    )
    reviewer, reviewer_received = build_scripted_model([APPROVED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert isinstance(outcome, PatchReady)
    assert len(reviewer_received) == 1
    assert any(
        IGNORED_INSTRUCTION_REASON in prompt
        for prompt in collect_user_prompts(engineer_received[-1])
    )


async def test_a_product_code_cause_never_ships_a_patch(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    product = FailureCause.PRODUCT_CODE
    engineer, _ = build_scripted_model([write_step(), submit_step("Prose", failure_cause=product)])
    reviewer, reviewer_received = build_scripted_model([APPROVED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert isinstance(outcome, PatchDropped)
    assert reviewer_received == []


async def test_a_yaml_file_that_does_not_parse_goes_back_to_the_engineer(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    path = ".claude/rules/api.yml"
    engineer, engineer_received = build_scripted_model(
        [
            write_step(path, "paths: [unclosed"),
            submit_step("Broken"),
            write_step(path, "paths: [api]"),
            submit_step("Fixed"),
        ]
    )
    reviewer, reviewer_received = build_scripted_model([APPROVED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert isinstance(outcome, PatchReady)
    assert len(reviewer_received) == 1
    assert any(
        f"{path} is not valid yaml" in prompt
        for prompt in collect_user_prompts(engineer_received[-1])
    )
    assert "unclosed" not in "".join(collect_user_prompts(engineer_received[-1]))


async def test_revisions_of_a_light_rung_use_the_light_engineer(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    main, main_received = build_scripted_model([write_step(), submit_step("First")])
    light, light_received = build_scripted_model([submit_step("Second")])
    reviewer, _ = build_scripted_model([REJECTED, APPROVED])
    run_input = make_run_input(main, reviewer, 1.0)
    roles = replace(run_input.roles, light_engineer=replace(run_input.roles.engineer, model=light))

    outcome = await handle_case_file(replace(run_input, roles=roles))

    assert isinstance(outcome, PatchReady)
    assert len(main_received) == 2
    assert len(light_received) == 1


async def test_revisions_of_a_strong_rung_keep_the_main_engineer(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    lint = GuardrailRung.LINT_RULE
    main, main_received = build_scripted_model(
        [write_step(), submit_step("First", lint), submit_step("Second", lint)]
    )
    light, light_received = build_scripted_model([submit_step("Light")])
    reviewer, _ = build_scripted_model([REJECTED, APPROVED])
    run_input = make_run_input(main, reviewer, 1.0)
    roles = replace(run_input.roles, light_engineer=replace(run_input.roles.engineer, model=light))

    await handle_case_file(replace(run_input, roles=roles))

    assert len(main_received) == 3
    assert light_received == []


UNPARSABLE: Step = ("output", {"unexpected": "value"})


async def test_zero_budget_stops_before_any_call(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, engineer_received = build_scripted_model([decline_step()])
    reviewer, _ = build_scripted_model([APPROVED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 0.0))

    assert outcome == BudgetExceeded(spent_in_dollars=0.0, limit_in_dollars=0.0)
    assert engineer_received == []


async def test_a_request_that_overspends_the_budget_stops_the_run(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, _ = build_scripted_model([write_step(), submit_step()])
    reviewer, _ = build_scripted_model([APPROVED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 0.000000001))

    assert isinstance(outcome, BudgetExceeded)
    assert outcome.spent_in_dollars > outcome.limit_in_dollars


async def test_path_that_turns_forbidden_after_approval_is_dropped(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, _ = build_scripted_model([write_step(), submit_step()])
    reviewer, _ = build_scripted_model([APPROVED])
    run_input = make_run_input(engineer, reviewer, 1.0)

    run_input = replace(
        run_input,
        dependencies=replace(run_input.dependencies, path_policy=ForbiddingAfterStagingPolicy()),
    )

    outcome = await handle_case_file(run_input)

    assert outcome == PatchDropped(reasons=(FORBIDDEN_PATH_DROP_REASON,))


async def test_a_forbidden_path_is_dropped_before_the_reviewer_is_asked(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, _ = build_scripted_model([write_step(), submit_step()])
    reviewer, reviewer_received = build_scripted_model([APPROVED])
    run_input = make_run_input(engineer, reviewer, 1.0)

    run_input = replace(
        run_input,
        dependencies=replace(run_input.dependencies, path_policy=ForbiddingAfterStagingPolicy()),
    )

    await handle_case_file(run_input)

    assert reviewer_received == []


async def test_a_flood_of_tool_calls_in_one_response_is_refused_and_the_case_ends(
    make_run_input: MakeRunInput,
) -> None:
    calls_per_response = TOOL_CALLS_PER_RESPONSE_MAX_COUNT + 1
    received: list[list[ModelMessage]] = []

    def flood(messages: list[ModelMessage], _info: AgentInfo) -> ModelResponse:
        received.append(messages)

        return ModelResponse(
            parts=[ToolCallPart("list_harness", {}) for _ in range(calls_per_response)]
        )

    engineer = FunctionModel(flood)
    reviewer = TestModel()

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 10.0))

    assert isinstance(outcome, PatchDropped)
    assert len(received) == TOOL_RETRIES_MAX_COUNT + 1


async def test_an_unaffordable_review_drops_the_finished_patch_and_keeps_it_for_inspection(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, _ = build_scripted_model([write_step(), submit_step()])
    reviewer, reviewer_received = build_scripted_model([APPROVED])
    run_input = make_run_input(engineer, reviewer, 1.0)
    budget = SequentialBudget(limit_in_dollars=0.001)

    outcome = await handle_case_file(replace(run_input, budget=budget))

    assert isinstance(outcome, PatchDropped)
    assert outcome.reasons == (BUDGET_BEFORE_REVIEW_REASON,)
    assert outcome.unpublished_patch is not None
    assert reviewer_received == []


async def test_a_review_that_cannot_be_parsed_drops_the_patch_without_crashing(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, _ = build_scripted_model([write_step(), submit_step()])
    reviewer, _ = build_scripted_model([UNPARSABLE] * 5)

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert isinstance(outcome, PatchDropped)
    assert outcome.reasons == (MODEL_BEHAVIOR_REASON,)
    assert outcome.unpublished_patch is not None


async def test_an_unparsable_review_is_asked_again_once_with_a_nudge(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    engineer, _ = build_scripted_model([write_step(), submit_step()])
    reviewer, reviewer_received = build_scripted_model([UNPARSABLE, UNPARSABLE, APPROVED])

    outcome = await handle_case_file(make_run_input(engineer, reviewer, 1.0))

    assert isinstance(outcome, PatchReady)
    assert not any(
        REVIEW_RETRY_NUDGE in prompt for prompt in collect_user_prompts(reviewer_received[0])
    )
    assert any(
        REVIEW_RETRY_NUDGE in prompt for prompt in collect_user_prompts(reviewer_received[-1])
    )
