from pathlib import Path

from antibody.contracts.patch.schema import PatchFile
from antibody.trial.command.schema import CommandRequest, CommandRunner
from antibody.trial.worktree.apply import write_patch_file
from antibody.trial.worktree.resolve import resolve_patch_target

SANDBOX_DIRECTORY = Path(".antibody/run/sandbox")


class HeadCommitUnreadableError(RuntimeError):
    pass


def read_head_commit(runner: CommandRunner, checkout_directory: Path) -> str:
    """Read the commit the checkout is on."""
    outcome = runner.run_command(
        CommandRequest(arguments=("git", "rev-parse", "HEAD"), working_directory=checkout_directory)
    )

    if outcome.exit_code != 0:
        raise HeadCommitUnreadableError

    return outcome.standard_output.strip()


def apply_staged_files(worktree_directory: Path, staged_files: tuple[PatchFile, ...]) -> None:
    """Write the staged files into a sandbox worktree after validating every path."""
    targets = tuple(resolve_patch_target(worktree_directory, file.path) for file in staged_files)

    for target, staged_file in zip(targets, staged_files, strict=True):
        write_patch_file(target, staged_file)
