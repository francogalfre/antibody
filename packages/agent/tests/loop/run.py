from collections.abc import Callable, Sequence

from pydantic import BaseModel
from pydantic_ai.messages import ModelMessage, ModelRequest, UserPromptPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.test import TestModel

from antibody.agent.critic.schema import CriticVerdict
from antibody.agent.loop.reasons import FORBIDDEN_PATH_DROP_REASON, MODEL_BEHAVIOR_REASON
from antibody.agent.loop.run import handle_group
from antibody.agent.loop.schema import GroupRunInput
from antibody.agent.outcome.schema import (
    BudgetExceeded,
    NoChangeNeeded,
    PatchDropped,
    PatchReady,
)
from antibody.contracts.patch.schema import Patch

type BuildScriptedModel = Callable[
    [Sequence[BaseModel]], tuple[FunctionModel, list[list[ModelMessage]]]
]
type MakeRunInput = Callable[
    [FunctionModel | TestModel, FunctionModel | TestModel, float], GroupRunInput
]

APPROVED = CriticVerdict(is_approved=True, reasons=("ok",))
REJECTED = CriticVerdict(is_approved=False, reasons=("rule is not testable",))


def collect_user_prompts(messages: list[ModelMessage]) -> list[str]:
    return [
        part.content
        for message in messages
        if isinstance(message, ModelRequest)
        for part in message.parts
        if isinstance(part, UserPromptPart) and isinstance(part.content, str)
    ]


async def test_happy_path_returns_a_valid_patch(
    allowed_patch: Patch, make_run_input: MakeRunInput
) -> None:
    proposer = TestModel(call_tools=[], custom_output_args=allowed_patch.model_dump(mode="json"))
    critic = TestModel(custom_output_args=APPROVED.model_dump(mode="json"))

    outcome = await handle_group(make_run_input(proposer, critic, 1.0))

    assert outcome == PatchReady(patch=allowed_patch)


async def test_no_change_needed_skips_the_critic(
    build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    proposer, _ = build_scripted_model([NoChangeNeeded(reason="rule already exists")])
    critic, critic_received = build_scripted_model([APPROVED])

    outcome = await handle_group(make_run_input(proposer, critic, 1.0))

    assert outcome == NoChangeNeeded(reason="rule already exists")
    assert critic_received == []


async def test_rejected_patch_is_revised_once_then_approved(
    allowed_patch: Patch, build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    proposer, proposer_received = build_scripted_model([allowed_patch, allowed_patch])
    critic, _ = build_scripted_model([REJECTED, APPROVED])

    outcome = await handle_group(make_run_input(proposer, critic, 1.0))

    assert outcome == PatchReady(patch=allowed_patch)

    assert any(
        "rule is not testable" in prompt for prompt in collect_user_prompts(proposer_received[1])
    )


async def test_second_rejection_drops_the_patch(
    allowed_patch: Patch, build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    proposer, proposer_received = build_scripted_model([allowed_patch])
    critic, critic_received = build_scripted_model([REJECTED])

    outcome = await handle_group(make_run_input(proposer, critic, 1.0))

    assert outcome == PatchDropped(reasons=("rule is not testable",))
    assert len(proposer_received) == 2
    assert len(critic_received) == 2


async def test_exhausted_budget_stops_before_any_call(
    allowed_patch: Patch, build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    proposer, proposer_received = build_scripted_model([allowed_patch])
    critic, _ = build_scripted_model([APPROVED])

    outcome = await handle_group(make_run_input(proposer, critic, 0.0))

    assert outcome == BudgetExceeded(spent_in_dollars=0.0, limit_in_dollars=0.0)
    assert proposer_received == []


async def test_token_limit_derived_from_the_budget_stops_the_run(
    allowed_patch: Patch, make_run_input: MakeRunInput
) -> None:
    proposer = TestModel(call_tools=[], custom_output_args=allowed_patch.model_dump(mode="json"))
    critic = TestModel(custom_output_args=APPROVED.model_dump(mode="json"))

    outcome = await handle_group(make_run_input(proposer, critic, 0.000000001))

    assert isinstance(outcome, BudgetExceeded)
    assert outcome.spent_in_dollars == outcome.limit_in_dollars


async def test_path_that_turns_forbidden_after_approval_is_dropped(
    allowed_patch: Patch,
    build_scripted_model: BuildScriptedModel,
    make_run_input: MakeRunInput,
    flip_path_policy: Callable[[GroupRunInput, Sequence[bool]], GroupRunInput],
) -> None:
    proposer, _ = build_scripted_model([allowed_patch])
    critic, _ = build_scripted_model([APPROVED])
    run_input = flip_path_policy(make_run_input(proposer, critic, 1.0), [True, False, True, False])

    outcome = await handle_group(run_input)

    assert outcome == PatchDropped(reasons=(FORBIDDEN_PATH_DROP_REASON,))


async def test_model_failure_is_reported_with_a_fixed_reason(
    forbidden_patch: Patch, build_scripted_model: BuildScriptedModel, make_run_input: MakeRunInput
) -> None:
    proposer, _ = build_scripted_model([forbidden_patch])
    critic, _ = build_scripted_model([APPROVED])

    outcome = await handle_group(make_run_input(proposer, critic, 1.0))

    assert outcome == PatchDropped(reasons=(MODEL_BEHAVIOR_REASON,))
