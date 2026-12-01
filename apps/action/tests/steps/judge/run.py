from datetime import UTC, datetime
from pathlib import Path

from antibody.action.artifact.paths import TRIAL_FILE_NAME
from antibody.action.artifact.read import read_artifact
from antibody.action.artifact.schema import TrialBundle, UndeterminedRun
from antibody.action.artifact.write import write_artifact
from antibody.action.environment.load import load_step_environment
from antibody.action.steps.judge.run import run_judge_step
from antibody.action.steps.schema import StepContext
from antibody.ai.memory.storage.local import LocalTextFileSystem


def build_context(tmp_path: Path, environment: dict[str, str]) -> StepContext:
    return StepContext(
        environment=load_step_environment(environment),
        process_environment=environment,
        checkout_directory=tmp_path,
        now=datetime(2026, 11, 19, tzinfo=UTC),
        file_system=LocalTextFileSystem(),
    )


def build_bundle() -> TrialBundle:
    return TrialBundle(
        results=(),
        problem_statement="The api package uses any",
        undetermined_runs=(UndeterminedRun(result_index=0, verdict_index=0, report_excerpt="x"),),
    )


async def test_without_a_decision_key_the_artifact_is_left_unchanged(tmp_path: Path) -> None:
    write_artifact(tmp_path, TRIAL_FILE_NAME, build_bundle())

    judged = await run_judge_step(build_context(tmp_path, {}))

    assert judged == build_bundle()
    assert read_artifact(tmp_path, TRIAL_FILE_NAME, TrialBundle) == build_bundle()


async def test_without_a_trial_artifact_nothing_happens(tmp_path: Path) -> None:
    judged = await run_judge_step(build_context(tmp_path, {"ANTIBODY_DECISION_KEY": "placeholder"}))

    assert judged is None
