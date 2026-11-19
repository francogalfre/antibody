from pathlib import Path

from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch, PatchFile
from antibody.trial.worktree.errors import PatchContentMissingError
from antibody.trial.worktree.patterns import PATCH_CONTENT_MISSING_MESSAGE
from antibody.trial.worktree.resolve import resolve_patch_target


def write_patch_file(target: Path, patch_file: PatchFile) -> None:
    """Write or delete one file of a patch at an already validated target.

    Args:
        target: Absolute path inside the worktree.
        patch_file: The change to apply.

    Raises:
        PatchContentMissingError: When a create or replace carries no content.
    """
    if patch_file.action is PatchAction.DELETE:
        target.unlink(missing_ok=True)
        return

    if patch_file.content is None:
        raise PatchContentMissingError(PATCH_CONTENT_MISSING_MESSAGE)

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(patch_file.content, encoding="utf-8")


def apply_patch_to_worktree(worktree_directory: Path, patch: Patch) -> None:
    """Apply every file of a patch inside a worktree after validating every path.

    Args:
        worktree_directory: Root of the worktree.
        patch: The patch to apply.

    Raises:
        UnsafePatchPathError: When any path escapes the worktree, nothing is written.
        PatchContentMissingError: When a create or replace carries no content.
    """
    targets = tuple(resolve_patch_target(worktree_directory, file.path) for file in patch.files)

    for target, patch_file in zip(targets, patch.files, strict=True):
        write_patch_file(target, patch_file)
