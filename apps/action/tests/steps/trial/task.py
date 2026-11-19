from pathlib import Path

from antibody.action.steps.trial.task import find_first_task, parse_task_commit
from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.command.schema import CommandOutcome

SHA = "a" * 40
PARENT = "b" * 40
LOG = f"{SHA}\x1f{PARENT}\x1fAdd the api\x1fDescription line\x1e"


def test_squash_commit_gives_the_parent_title_and_description() -> None:
    task = parse_task_commit(12, LOG)

    assert task is not None
    assert (task.base_commit_sha, task.title, task.description) == (
        PARENT,
        "Add the api",
        "Description line",
    )


def test_empty_log_gives_no_task() -> None:
    assert parse_task_commit(12, "") is None


def test_first_pull_request_with_a_commit_is_used(tmp_path: Path) -> None:
    empty = CommandOutcome(exit_code=0, standard_output="", standard_error="", is_timed_out=False)
    found = CommandOutcome(exit_code=0, standard_output=LOG, standard_error="", is_timed_out=False)
    runner = ScriptedCommandRunner([empty, found])

    task = find_first_task(runner, tmp_path, (10, 12))

    assert task is not None
    assert task.pull_request_number == 12
