from pathlib import Path

from antibody.action.steps.trial.limits import FIELD_SEPARATOR, RECORD_SEPARATOR, TASK_LOG_FORMAT
from antibody.action.steps.trial.schema import TaskCommit
from antibody.trial.command.schema import CommandRequest, CommandRunner


def parse_task_commit(pull_request_number: int, log_output: str) -> TaskCommit | None:
    """Read the merge commit of a pull request: its first parent, title and description."""
    record = log_output.split(RECORD_SEPARATOR, maxsplit=1)[0].strip()

    if not record:
        return None

    _, parents, title, description = record.split(FIELD_SEPARATOR)
    parent_shas = parents.split()

    if not parent_shas:
        return None

    return TaskCommit(
        pull_request_number=pull_request_number,
        base_commit_sha=parent_shas[0],
        title=title,
        description=description.strip(),
    )


def find_task_commit(
    runner: CommandRunner, checkout_directory: Path, pull_request_number: int
) -> TaskCommit | None:
    """Find the squash or merge commit of a pull request in the history, by its number."""
    arguments = (
        "git",
        "log",
        "-n",
        "1",
        "--fixed-strings",
        f"--grep=(#{pull_request_number})",
        TASK_LOG_FORMAT,
    )
    outcome = runner.run_command(
        CommandRequest(arguments=arguments, working_directory=checkout_directory)
    )

    if outcome.exit_code != 0:
        return None

    return parse_task_commit(pull_request_number, outcome.standard_output)


def find_first_task(
    runner: CommandRunner, checkout_directory: Path, pull_request_numbers: tuple[int, ...]
) -> TaskCommit | None:
    """Return the first pull request of the list that has a commit in the history."""
    for number in pull_request_numbers:
        task = find_task_commit(runner, checkout_directory, number)

        if task is not None:
            return task

    return None
