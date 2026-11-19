from antibody.trial.agent.command import build_agent_arguments, build_task_text
from antibody.trial.agent.errors import CodingAgentUnavailableError
from antibody.trial.agent.limits import AGENT_OUTPUT_EXCERPT_MAX_LENGTH, AGENT_TIMEOUT_IN_SECONDS
from antibody.trial.agent.schema import CodingAgentReport, CodingAgentRequest
from antibody.trial.command.schema import CommandRequest, CommandRunner


def run_coding_agent(runner: CommandRunner, request: CodingAgentRequest) -> CodingAgentReport:
    """Run the team's coding agent headless on one task inside a worktree.

    Args:
        runner: Runs the command.
        request: Agent, task title and description, worktree and credential environment.

    Returns:
        Whether the agent finished cleanly, and the tail of its output.

    Raises:
        CodingAgentUnavailableError: When the coding agent executable is not installed.
    """
    task_text = build_task_text(request.task_title, request.task_description)
    arguments = build_agent_arguments(request.agent, task_text, request.worktree_directory)

    outcome = runner.run_command(
        CommandRequest(
            arguments=arguments,
            working_directory=request.worktree_directory,
            environment=request.credential_environment,
            timeout_in_seconds=AGENT_TIMEOUT_IN_SECONDS,
        )
    )

    if outcome.has_failed_to_start:
        raise CodingAgentUnavailableError(request.agent.value)

    is_completed = outcome.exit_code == 0 and not outcome.is_timed_out
    excerpt = outcome.standard_output[-AGENT_OUTPUT_EXCERPT_MAX_LENGTH:]

    return CodingAgentReport(is_completed=is_completed, output_excerpt=excerpt)
