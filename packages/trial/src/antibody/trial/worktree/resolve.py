from pathlib import Path, PurePosixPath

from antibody.trial.command.inside import is_path_inside_directory
from antibody.trial.worktree.errors import UnsafePatchPathError
from antibody.trial.worktree.patterns import GIT_DIRECTORY_NAME, UNSAFE_PATCH_PATH_MESSAGE


def is_relative_path_safe(relative_path: PurePosixPath) -> bool:
    """Tell whether a patch path is relative, stays down, and avoids the git directory.

    Args:
        relative_path: Path from the patch.

    Returns:
        True when the path is a plain relative path outside .git.
    """
    if relative_path.is_absolute() or not relative_path.parts:
        return False

    return ".." not in relative_path.parts and relative_path.parts[0] != GIT_DIRECTORY_NAME


def resolve_patch_target(worktree_directory: Path, relative_path: str) -> Path:
    """Resolve a patch path inside a worktree, refusing escapes and symlinks.

    Args:
        worktree_directory: Root of the worktree.
        relative_path: Repository-relative path from the patch.

    Returns:
        The absolute path the patch may write.

    Raises:
        UnsafePatchPathError: When the path escapes the worktree or crosses a symlink.
    """
    pure_path = PurePosixPath(relative_path)

    if not is_relative_path_safe(pure_path):
        raise UnsafePatchPathError(UNSAFE_PATCH_PATH_MESSAGE)

    current = worktree_directory

    for part in pure_path.parts:
        current = current / part

        if current.is_symlink():
            raise UnsafePatchPathError(UNSAFE_PATCH_PATH_MESSAGE)

    if not is_path_inside_directory(current, worktree_directory):
        raise UnsafePatchPathError(UNSAFE_PATCH_PATH_MESSAGE)

    return current
