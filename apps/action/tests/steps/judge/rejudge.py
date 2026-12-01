from collections.abc import Iterator

import pytest
from pydantic_ai.models import override_allow_model_requests

from antibody.action.artifact.schema import TrialBundle, UndeterminedRun
from antibody.action.steps.judge.rejudge import rejudge_bundle
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
from antibody.ai.shared.models.fake import ScriptedDecisionModel
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.trial.enums import JudgeMethod, TrialAgent
from antibody.contracts.trial.schema import JudgeVerdict, TrialResult

UNDETERMINED = JudgeVerdict(
    is_problem_repeated=None, method=JudgeMethod.UNDETERMINED, explanation=""
)
CHECKED_REPEAT = JudgeVerdict(
    is_problem_repeated=True, method=JudgeMethod.LINT_RULE, explanation=""
)


@pytest.fixture(autouse=True)
def allow_scripted_decisions() -> Iterator[None]:
    with override_allow_model_requests(allow_model_requests=True):
        yield


def build_result() -> TrialResult:
    return TrialResult(
        group_fingerprint="abc",
        agent=TrialAgent.CLAUDE_CODE,
        task_pull_request_number=7,
        repeated_without_patch_count=1,
        repeated_with_patch_count=0,
        undetermined_without_patch_count=2,
        undetermined_with_patch_count=3,
        verdicts=(CHECKED_REPEAT, *([UNDETERMINED] * 5)),
    )


def build_bundle() -> TrialBundle:
    runs = tuple(
        UndeterminedRun(result_index=0, verdict_index=index, report_excerpt=f"report {index}")
        for index in range(1, 6)
    )

    return TrialBundle(
        results=(build_result(),),
        problem_statement="The api package uses any",
        undetermined_runs=runs,
    )


def build_decision(model: ScriptedDecisionModel) -> ModelAssignment:
    return ModelAssignment(model=model, prices=ModelPrices(0.042, 0.0))


async def test_undetermined_runs_are_decided_and_the_counts_are_rewritten() -> None:
    model = ScriptedDecisionModel({"is_problem_repeated": 0.9})

    judged = await rejudge_bundle(
        build_bundle(), build_decision(model), SequentialBudget(limit_in_dollars=1.0)
    )

    result = judged.results[0]
    assert len(model.requests) == 5
    assert judged.undetermined_runs == ()
    assert result.verdicts[0] is not None
    assert result.verdicts[0].method is JudgeMethod.LINT_RULE
    assert all(verdict.method is JudgeMethod.MODEL for verdict in result.verdicts[1:])
    assert (result.repeated_without_patch_count, result.repeated_with_patch_count) == (3, 3)
    assert (result.undetermined_without_patch_count, result.undetermined_with_patch_count) == (0, 0)


async def test_runs_the_model_cannot_answer_stay_undetermined() -> None:
    model = ScriptedDecisionModel({}, is_unavailable=True)

    judged = await rejudge_bundle(
        build_bundle(), build_decision(model), SequentialBudget(limit_in_dollars=1.0)
    )

    assert judged == build_bundle()
