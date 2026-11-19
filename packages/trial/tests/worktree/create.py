from pathlib import Path

import pytest

from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction, RunMode
from antibody.contracts.patch.schema import Patch, PatchFile
from antibody.trial.command.fake import ScriptedCommandRunner
from antibody.trial.command.schema import CommandOutcome
from antibody.trial.worktree.apply import apply_patch_to_worktree
from antibody.trial.worktree.create import add_worktree, remove_worktree
from antibody.trial.worktree.errors import (
    UnsafePatchPathError,
    WorktreeCommandError,
    WorktreeOutsideWorkspaceError,
)
from antibody.trial.worktree.schema import WorktreeRequest

FAILURE = CommandOutcome(exit_code=1, standard_output="", standard_error="no", is_timed_out=False)


def build_request(tmp_path: Path, name: str = "side") -> WorktreeRequest:
    return WorktreeRequest(
        repository_directory=tmp_path / "repository",
        workspace_directory=tmp_path / "workspace",
        worktree_directory=tmp_path / "workspace" / name,
        commit_sha="abc1234",
    )


def build_patch(*files: PatchFile) -> Patch:
    return Patch(
        mode=RunMode.IMPROVEMENT,
        group_fingerprint="group",
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        risk_tier=RiskTier.STANDARD,
        title="Add rule",
        summary="summary",
        reasoning="reasoning",
        files=files,
        evidence_urls=("https://example.com/1",),
    )


def build_file(path: str, action: PatchAction = PatchAction.CREATE) -> PatchFile:
    content = None if action is PatchAction.DELETE else "text"
    return PatchFile(path=path, action=action, content=content, reason="why")


def test_add_worktree_builds_a_detached_git_command(tmp_path: Path) -> None:
    runner = ScriptedCommandRunner()
    request = build_request(tmp_path)

    add_worktree(runner, request)

    assert runner.requests[0].arguments == (
        "git",
        "worktree",
        "add",
        "--detach",
        str(request.worktree_directory),
        "abc1234",
    )


def test_add_worktree_outside_the_workspace_is_rejected(tmp_path: Path) -> None:
    request = build_request(tmp_path, "../escape")

    with pytest.raises(WorktreeOutsideWorkspaceError):
        add_worktree(ScriptedCommandRunner(), request)


def test_failed_git_command_raises(tmp_path: Path) -> None:
    with pytest.raises(WorktreeCommandError):
        remove_worktree(ScriptedCommandRunner([FAILURE]), build_request(tmp_path))


def test_patch_writes_files_inside_the_worktree(tmp_path: Path) -> None:
    patch = build_patch(build_file("docs/rule.md"))

    apply_patch_to_worktree(tmp_path, patch)

    assert (tmp_path / "docs" / "rule.md").read_text() == "text"


def test_parent_directory_escape_is_rejected(tmp_path: Path) -> None:
    patch = build_patch(build_file("../outside.md"))

    with pytest.raises(UnsafePatchPathError):
        apply_patch_to_worktree(tmp_path, patch)


def test_absolute_path_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(UnsafePatchPathError):
        apply_patch_to_worktree(tmp_path, build_patch(build_file("/etc/passwd")))


def test_git_directory_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(UnsafePatchPathError):
        apply_patch_to_worktree(tmp_path, build_patch(build_file(".git/hooks/pre-commit")))


def test_symlinked_directory_is_rejected_and_nothing_is_written(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    worktree = tmp_path / "worktree"
    worktree.mkdir()
    (worktree / "link").symlink_to(outside)
    patch = build_patch(build_file("fine.md"), build_file("link/file.md"))

    with pytest.raises(UnsafePatchPathError):
        apply_patch_to_worktree(worktree, patch)

    assert not (worktree / "fine.md").exists()
    assert not (outside / "file.md").exists()


def test_delete_removes_the_file(tmp_path: Path) -> None:
    (tmp_path / "old.md").write_text("old")

    apply_patch_to_worktree(tmp_path, build_patch(build_file("old.md", PatchAction.DELETE)))

    assert not (tmp_path / "old.md").exists()
