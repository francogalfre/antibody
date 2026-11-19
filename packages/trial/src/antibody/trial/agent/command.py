from pathlib import Path

from antibody.contracts.trial.enums import TrialAgent
from antibody.trial.agent.flags import (
    CLAUDE_ALLOWED_TOOLS,
    CLAUDE_EXECUTABLE,
    CLAUDE_OUTPUT_FORMAT,
    CLAUDE_PERMISSION_MODE,
    CODEX_EXECUTABLE,
    CODEX_SANDBOX_MODE,
    TASK_PREFIX,
)


def build_task_text(task_title: str, task_description: str) -> str:
    """Build the task from the pull request title and description only.

    Args:
        task_title: Title of the old pull request.
        task_description: Description of the old pull request.

    Returns:
        The task text, never starting with a dash so it cannot read as a flag.
    """
    return f"{TASK_PREFIX}{task_title}\n\n{task_description}"


def build_claude_arguments(task_text: str) -> tuple[str, ...]:
    """Build the Claude Code headless command with read and edit tools only.

    Args:
        task_text: The task to give it.

    Returns:
        The argument list, executable first.
    """
    return (
        CLAUDE_EXECUTABLE,
        "-p",
        task_text,
        "--allowedTools",
        CLAUDE_ALLOWED_TOOLS,
        "--permission-mode",
        CLAUDE_PERMISSION_MODE,
        "--output-format",
        CLAUDE_OUTPUT_FORMAT,
    )


def build_codex_arguments(task_text: str, worktree_directory: Path) -> tuple[str, ...]:
    """Build the Codex non-interactive command in a workspace-write sandbox.

    Args:
        task_text: The task to give it.
        worktree_directory: The worktree it works in.

    Returns:
        The argument list, executable first.
    """
    return (
        CODEX_EXECUTABLE,
        "exec",
        "--sandbox",
        CODEX_SANDBOX_MODE,
        "--cd",
        str(worktree_directory),
        "--ephemeral",
        task_text,
    )


def build_agent_arguments(
    agent: TrialAgent, task_text: str, worktree_directory: Path
) -> tuple[str, ...]:
    """Build the headless command for a coding agent, limited to reading and editing.

    Args:
        agent: Which coding agent to run.
        task_text: The task to give it.
        worktree_directory: The worktree it works in.

    Returns:
        The argument list, executable first.
    """
    match agent:
        case TrialAgent.CLAUDE_CODE:
            return build_claude_arguments(task_text)

        case TrialAgent.CODEX:
            return build_codex_arguments(task_text, worktree_directory)
