from pathlib import Path

import pytest

from antibody.contracts.patch.limits import CHECK_OUTPUT_MAX_LENGTH
from antibody.trial.check.run import run_check
from antibody.trial.check.schema import CheckRequest
from antibody.trial.command.errors import CommandNotAllowedError
from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.command.schema import CommandOutcome

WORKTREE = Path("/workspace/side-0")


def build_outcome(exit_code: int, output: str, *, is_timed_out: bool = False) -> CommandOutcome:
    return CommandOutcome(
        exit_code=exit_code, standard_output=output, standard_error="", is_timed_out=is_timed_out
    )


def test_passing_check_is_reported_as_passing() -> None:
    runner = ScriptedCommandRunner([build_outcome(0, "ok")])

    result = run_check(runner, CheckRequest(command="bun run lint", worktree_directory=WORKTREE))

    assert result.is_passing
    assert runner.requests[0].arguments == ("bun", "run", "lint")


def test_output_excerpt_keeps_the_tail_within_the_cap() -> None:
    long_output = "a" * CHECK_OUTPUT_MAX_LENGTH + "THE END"
    runner = ScriptedCommandRunner([build_outcome(1, long_output)])

    result = run_check(runner, CheckRequest(command="make lint", worktree_directory=WORKTREE))

    assert not result.is_passing
    assert len(result.output_excerpt) == CHECK_OUTPUT_MAX_LENGTH
    assert result.output_excerpt.endswith("THE END")


def test_timed_out_check_does_not_pass() -> None:
    runner = ScriptedCommandRunner([build_outcome(-1, "", is_timed_out=True)])

    result = run_check(runner, CheckRequest(command="make test", worktree_directory=WORKTREE))

    assert not result.is_passing


def test_empty_check_command_is_rejected() -> None:
    with pytest.raises(CommandNotAllowedError):
        run_check(ScriptedCommandRunner(), CheckRequest(command="  ", worktree_directory=WORKTREE))
