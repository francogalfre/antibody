import os
from pathlib import Path

from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction, RunMode
from antibody.contracts.patch.schema import Patch, PatchFile
from antibody.trial.check.run import run_check
from antibody.trial.check.schema import CheckRequest
from antibody.trial.command.policy import build_allowed_executables
from antibody.trial.command.real import SubprocessCommandRunner
from antibody.trial.command.schema import CommandRequest
from antibody.trial.history.read import read_history
from antibody.trial.history.schema import HistoryRequest
from antibody.trial.worktree.apply import apply_patch_to_worktree
from antibody.trial.worktree.create import add_worktree, remove_worktree
from antibody.trial.worktree.schema import WorktreeRequest

IDENTITY = ("-c", "user.name=Tester", "-c", "user.email=tester@example.com")


def run_git(runner: SubprocessCommandRunner, repository: Path, *arguments: str) -> str:
    outcome = runner.run_command(
        CommandRequest(arguments=("git", *arguments), working_directory=repository)
    )
    assert outcome.exit_code == 0, outcome.standard_error

    return outcome.standard_output.strip()


def commit_files(
    runner: SubprocessCommandRunner, repository: Path, names: tuple[str, ...], number: int
) -> None:
    for name in names:
        (repository / name).write_text(f"version {number}")

    run_git(runner, repository, "add", "-A")
    run_git(runner, repository, *IDENTITY, "commit", "-m", f"commit {number}")


def test_worktree_patch_check_and_history_work_against_a_real_repository(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    repository = workspace / "repository"
    repository.mkdir(parents=True)
    allowed = build_allowed_executables(("git status --short",))
    runner = SubprocessCommandRunner(workspace, allowed, dict(os.environ))

    run_git(runner, repository, "init", "-b", "main")
    commit_files(runner, repository, ("a.py", "b.py"), 1)
    commit_files(runner, repository, ("a.py", "b.py"), 2)
    commit_files(runner, repository, ("c.py",), 3)
    base_sha = run_git(runner, repository, "rev-parse", "HEAD")

    request = WorktreeRequest(
        repository_directory=repository,
        workspace_directory=workspace,
        worktree_directory=workspace / "patched",
        commit_sha=base_sha,
    )
    add_worktree(runner, request)

    assert (request.worktree_directory / "c.py").exists()

    patch = Patch(
        mode=RunMode.IMPROVEMENT,
        group_fingerprint="group",
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        risk_tier=RiskTier.STANDARD,
        title="Add rule",
        summary="summary",
        reasoning="reasoning",
        files=(PatchFile(path="AGENTS.md", action=PatchAction.CREATE, content="rule", reason="r"),),
        evidence_urls=("https://example.com/1",),
    )
    apply_patch_to_worktree(request.worktree_directory, patch)

    check = run_check(
        runner,
        CheckRequest(command="git status --short", worktree_directory=request.worktree_directory),
    )

    assert check.is_passing
    assert "AGENTS.md" in check.output_excerpt

    pairs = read_history(runner, HistoryRequest(repository_directory=repository))

    assert [(pair.first_path, pair.second_path, pair.commit_count) for pair in pairs] == [
        ("a.py", "b.py", 2)
    ]

    remove_worktree(runner, request)

    assert not request.worktree_directory.exists()
