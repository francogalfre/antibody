from collections.abc import Callable, Sequence

from pydantic import JsonValue
from pydantic_ai.messages import ModelMessage
from pydantic_ai.models.function import FunctionModel

from antibody.ai.judge.agent import decide_if_problem_repeated
from antibody.ai.judge.schema import DeterministicSignal, JudgeRequest, ModelJudgment
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.trial.enums import JudgeMethod

type Step = tuple[str, dict[str, JsonValue]]
type BuildScriptedModel = Callable[[Sequence[Step]], tuple[FunctionModel, list[list[ModelMessage]]]]


def build_request(model: FunctionModel, signal: DeterministicSignal | None) -> JudgeRequest:
    return JudgeRequest(
        signal=signal,
        original_comment="Never use any in the api.",
        trial_output="def get(id: any): ...",
        judge=ModelAssignment(model=model, prices=ModelPrices(1.0, 1.0)),
        budget=SequentialBudget(limit_in_dollars=1.0),
    )


async def test_a_lint_signal_decides_without_calling_a_model(
    build_scripted_model: BuildScriptedModel,
) -> None:
    model, received = build_scripted_model([("output", {})])
    signal = DeterministicSignal(method=JudgeMethod.LINT_RULE, has_problem=True, detail="no-any")

    verdict = await decide_if_problem_repeated(build_request(model, signal))

    assert verdict.is_problem_repeated
    assert verdict.method is JudgeMethod.LINT_RULE
    assert received == []


async def test_a_passing_test_means_the_problem_did_not_repeat(
    build_scripted_model: BuildScriptedModel,
) -> None:
    model, _ = build_scripted_model([("output", {})])
    signal = DeterministicSignal(method=JudgeMethod.TEST, has_problem=False, detail="passed")

    verdict = await decide_if_problem_repeated(build_request(model, signal))

    assert not verdict.is_problem_repeated
    assert verdict.method is JudgeMethod.TEST


async def test_without_a_signal_the_cheap_model_judges_with_the_comment_as_rubric(
    build_scripted_model: BuildScriptedModel,
) -> None:
    judgment = ModelJudgment(is_problem_repeated=True, explanation="It uses any again.")
    model, received = build_scripted_model([("output", judgment.model_dump(mode="json"))])

    verdict = await decide_if_problem_repeated(build_request(model, None))

    assert verdict.is_problem_repeated
    assert verdict.method is JudgeMethod.MODEL
    assert len(received) == 1
