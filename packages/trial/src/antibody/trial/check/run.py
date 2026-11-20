from antibody.contracts.patch.schema import CheckResult
from antibody.trial.check.limits import (
    CHECK_OUTPUT_EXCERPT_MAX_LENGTH,
    CHECK_TIMED_OUT_EXCERPT,
    CHECK_TIMEOUT_IN_SECONDS,
)
from antibody.trial.check.schema import CheckRequest
from antibody.trial.command.parse import parse_command_text
from antibody.trial.command.schema import CommandOutcome, CommandRequest, CommandRunner


def build_output_excerpt(outcome: CommandOutcome) -> str:
    """Keep the tail of the combined output, where failures are reported.

    Args:
        outcome: How the check command ended.

    Returns:
        At most the excerpt limit of characters.
    """
    if outcome.is_timed_out:
        return CHECK_TIMED_OUT_EXCERPT

    combined_output = f"{outcome.standard_output}\n{outcome.standard_error}".strip()

    return combined_output[-CHECK_OUTPUT_EXCERPT_MAX_LENGTH:]


def run_check(runner: CommandRunner, request: CheckRequest) -> CheckResult:
    """Run the repository's own check command in a worktree.

    Args:
        runner: Runs the command.
        request: The check command line and the worktree to run it in.

    Returns:
        Whether it passed, with a capped output excerpt.

    Raises:
        CommandNotAllowedError: When the command is empty or not allowed by the runner.
    """
    arguments = parse_command_text(request.command)

    outcome = runner.run_command(
        CommandRequest(
            arguments=arguments,
            working_directory=request.worktree_directory,
            timeout_in_seconds=CHECK_TIMEOUT_IN_SECONDS,
        )
    )

    return CheckResult(
        command=request.command,
        is_passing=outcome.exit_code == 0 and not outcome.is_timed_out,
        output_excerpt=build_output_excerpt(outcome),
    )
