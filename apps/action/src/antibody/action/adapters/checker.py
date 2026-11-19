from collections.abc import Mapping
from pathlib import Path

from antibody.action.adapters.limits import NO_COMMAND_EXCERPT
from antibody.action.adapters.sandbox import SANDBOX_DIRECTORY, apply_staged_files, read_head_commit
from antibody.agent.tools.enums import CheckKind
from antibody.contracts.patch.schema import CheckResult, PatchFile
from antibody.trial.check.run import run_check
from antibody.trial.check.schema import CheckRequest
from antibody.trial.command.schema import CommandRunner
from antibody.trial.worktree.create import add_worktree, remove_worktree
from antibody.trial.worktree.schema import WorktreeRequest


class SandboxCheckRunner:
    def __init__(
        self, checkout_directory: Path, runner: CommandRunner, commands: Mapping[CheckKind, str]
    ) -> None:
        self.checkout_directory = checkout_directory
        self.runner = runner
        self.commands = commands

    def build_worktree_request(self) -> WorktreeRequest:
        """Name the sandbox worktree, at the commit the checkout is on."""
        return WorktreeRequest(
            repository_directory=self.checkout_directory,
            workspace_directory=self.checkout_directory,
            worktree_directory=self.checkout_directory / SANDBOX_DIRECTORY,
            commit_sha=read_head_commit(self.runner, self.checkout_directory),
        )

    def run_check(self, check_kind: CheckKind, staged_files: tuple[PatchFile, ...]) -> CheckResult:
        """Run the repository's own check on the staged files inside a throwaway worktree."""
        command = self.commands.get(check_kind)

        if command is None:
            return CheckResult(
                command=check_kind.value, is_passing=False, output_excerpt=NO_COMMAND_EXCERPT
            )

        request = self.build_worktree_request()
        add_worktree(self.runner, request)

        try:
            apply_staged_files(request.worktree_directory, staged_files)

            return run_check(
                self.runner,
                CheckRequest(command=command, worktree_directory=request.worktree_directory),
            )

        finally:
            remove_worktree(self.runner, request)
