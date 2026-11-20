import pytest

from antibody.action.environment.load import load_step_environment
from antibody.action.steps.trial.errors import DecisionKeyPresentError
from antibody.action.steps.trial.guard import ensure_no_decision_key
from antibody.action.steps.trial.undetermined import describe_problem, list_undetermined_runs
from antibody.action.testing.builders import build_group
from antibody.contracts.trial.enums import JudgeMethod, TrialAgent
from antibody.contracts.trial.schema import JudgeVerdict, TrialResult

DECIDED = JudgeVerdict(is_problem_repeated=False, method=JudgeMethod.LINT_RULE, explanation="")
UNDETERMINED = JudgeVerdict(
    is_problem_repeated=None, method=JudgeMethod.UNDETERMINED, explanation=""
)


def test_the_report_of_each_undetermined_run_is_kept_by_position() -> None:
    result = TrialResult(
        group_fingerprint="abc",
        agent=TrialAgent.CODEX,
        task_pull_request_number=1,
        repeated_without_patch_count=0,
        repeated_with_patch_count=0,
        undetermined_without_patch_count=1,
        undetermined_with_patch_count=1,
        verdicts=(DECIDED, UNDETERMINED, DECIDED, DECIDED, DECIDED, UNDETERMINED),
    )

    runs = list_undetermined_runs(0, result, ["a", "b", "c", "d", "e", "f"])

    assert [(run.verdict_index, run.report_excerpt) for run in runs] == [(1, "b"), (5, "f")]


def test_the_problem_is_the_reader_label_of_the_group() -> None:
    assert describe_problem(build_group((1, 2))) == "The api package uses any"


def test_the_trial_step_refuses_to_start_with_the_decision_key() -> None:
    with pytest.raises(DecisionKeyPresentError):
        ensure_no_decision_key(load_step_environment({"ANTIBODY_DECISION_KEY": "placeholder"}))


def test_the_trial_step_starts_without_the_decision_key() -> None:
    ensure_no_decision_key(load_step_environment({"ANTIBODY_CODING_AGENT_TOKEN": "placeholder"}))
