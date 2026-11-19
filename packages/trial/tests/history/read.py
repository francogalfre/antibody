from pathlib import Path

import pytest

from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.command.schema import CommandOutcome
from antibody.trial.history.errors import HistoryCommandError
from antibody.trial.history.read import read_history
from antibody.trial.history.schema import HistoryRequest

REPOSITORY = Path("/repository")
LOG_OUTPUT = "\x1e\na.py\nb.py\n\x1e\na.py\nb.py\nc.py\n\x1e\nc.py\nd.py\n\x1e\nb.py\n"


def build_outcome(exit_code: int, output: str) -> CommandOutcome:
    return CommandOutcome(
        exit_code=exit_code, standard_output=output, standard_error="", is_timed_out=False
    )


def test_files_that_change_together_are_counted() -> None:
    runner = ScriptedCommandRunner([build_outcome(0, LOG_OUTPUT)])

    pairs = read_history(runner, HistoryRequest(repository_directory=REPOSITORY))

    assert [(pair.first_path, pair.second_path, pair.commit_count) for pair in pairs] == [
        ("a.py", "b.py", 2)
    ]


def test_focus_paths_keep_only_pairs_that_include_them() -> None:
    log_output = "\x1e\na.py\nb.py\n\x1e\na.py\nb.py\n\x1e\nc.py\nd.py\n\x1e\nc.py\nd.py\n"
    runner = ScriptedCommandRunner([build_outcome(0, log_output)])
    request = HistoryRequest(repository_directory=REPOSITORY, focus_paths=("c.py",))

    pairs = read_history(runner, request)

    assert [(pair.first_path, pair.second_path) for pair in pairs] == [("c.py", "d.py")]


def test_history_command_is_bounded() -> None:
    runner = ScriptedCommandRunner([build_outcome(0, "")])

    read_history(runner, HistoryRequest(repository_directory=REPOSITORY))

    assert runner.requests[0].arguments[-2:] == ("-n", "200")


def test_failed_git_log_raises() -> None:
    runner = ScriptedCommandRunner([build_outcome(128, "")])

    with pytest.raises(HistoryCommandError):
        read_history(runner, HistoryRequest(repository_directory=REPOSITORY))
