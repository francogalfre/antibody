from antibody.trial.command.schema import CommandRequest, CommandRunner
from antibody.trial.history.count import count_co_changes
from antibody.trial.history.errors import HistoryCommandError
from antibody.trial.history.limits import HISTORY_COMMAND_FAILED_MESSAGE, HISTORY_COMMIT_LIMIT
from antibody.trial.history.parse import parse_commit_file_sets
from antibody.trial.history.schema import CoChangePair, HistoryRequest


def read_history(runner: CommandRunner, request: HistoryRequest) -> tuple[CoChangePair, ...]:
    """Find files that change together in a bounded slice of git history.

    Args:
        runner: Runs git.
        request: Repository directory and optional paths to focus on.

    Returns:
        Co-change pairs with commit counts, most frequent first.

    Raises:
        HistoryCommandError: When git log fails.
    """
    arguments = (
        "git",
        "log",
        "--name-only",
        "--no-merges",
        "--pretty=format:%x1e",
        "-n",
        str(HISTORY_COMMIT_LIMIT),
    )
    outcome = runner.run_command(
        CommandRequest(arguments=arguments, working_directory=request.repository_directory)
    )

    if outcome.exit_code != 0:
        raise HistoryCommandError(HISTORY_COMMAND_FAILED_MESSAGE)

    file_sets = parse_commit_file_sets(outcome.standard_output)

    return count_co_changes(file_sets, request.focus_paths)
