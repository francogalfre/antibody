from antibody.trial.command.inside import is_path_inside_directory
from antibody.trial.command.schema import CommandRequest, CommandRunner
from antibody.trial.worktree.errors import WorktreeCommandError, WorktreeOutsideWorkspaceError
from antibody.trial.worktree.patterns import (
    WORKTREE_COMMAND_FAILED_MESSAGE,
    WORKTREE_OUTSIDE_WORKSPACE_MESSAGE,
)
from antibody.trial.worktree.schema import WorktreeRequest


def add_worktree(runner: CommandRunner, request: WorktreeRequest) -> None:
    """Check out a commit into a new detached git worktree.

    Args:
        runner: Runs the git command.
        request: Repository, workspace, target directory and commit.

    Raises:
        WorktreeOutsideWorkspaceError: When the target directory leaves the workspace.
        WorktreeCommandError: When git refuses to add the worktree.
    """
    if not is_path_inside_directory(request.worktree_directory, request.workspace_directory):
        raise WorktreeOutsideWorkspaceError(WORKTREE_OUTSIDE_WORKSPACE_MESSAGE)

    arguments = (
        "git",
        "worktree",
        "add",
        "--detach",
        str(request.worktree_directory),
        request.commit_sha,
    )
    outcome = runner.run_command(
        CommandRequest(arguments=arguments, working_directory=request.repository_directory)
    )

    if outcome.exit_code != 0:
        raise WorktreeCommandError(WORKTREE_COMMAND_FAILED_MESSAGE)


def remove_worktree(runner: CommandRunner, request: WorktreeRequest) -> None:
    """Remove a git worktree, discarding whatever the coding agent left in it.

    Args:
        runner: Runs the git command.
        request: Repository, workspace, target directory and commit.

    Raises:
        WorktreeCommandError: When git refuses to remove the worktree.
    """
    arguments = ("git", "worktree", "remove", "--force", str(request.worktree_directory))
    outcome = runner.run_command(
        CommandRequest(arguments=arguments, working_directory=request.repository_directory)
    )

    if outcome.exit_code != 0:
        raise WorktreeCommandError(WORKTREE_COMMAND_FAILED_MESSAGE)
