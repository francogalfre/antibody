import re
import unicodedata
from collections.abc import Callable
from pathlib import Path, PurePosixPath

from antibody.harness.allowlist.enums import PathDenialReason

CONTROL_CHARACTER_PATTERN = re.compile(r"[\x00-\x1f\x7f]")
DRIVE_PREFIX_PATTERN = re.compile(r"^[A-Za-z]:")
DISALLOWED_CHARACTER_PATTERN = re.compile(r"[^A-Za-z0-9._@+/-]")


def _has_control_character(path: str) -> bool:
    return CONTROL_CHARACTER_PATTERN.search(path) is not None


def _is_not_normalized(path: str) -> bool:
    return unicodedata.normalize("NFKC", path) != path


def _has_empty_segment(path: str) -> bool:
    return "" in path.split("/")


def _has_current_segment(path: str) -> bool:
    return "." in path.split("/")


def _has_parent_segment(path: str) -> bool:
    return ".." in path.split("/")


def _has_trailing_dot_or_space(path: str) -> bool:
    return any(segment.endswith((".", " ")) for segment in path.split("/"))


def _has_alternate_data_stream(path: str) -> bool:
    return ":" in path


def _has_disallowed_character(path: str) -> bool:
    return DISALLOWED_CHARACTER_PATTERN.search(path) is not None


REJECTIONS: tuple[tuple[Callable[[str], bool], PathDenialReason], ...] = (
    (lambda path: path == "", PathDenialReason.EMPTY_PATH),
    (_has_control_character, PathDenialReason.CONTROL_CHARACTER),
    (_is_not_normalized, PathDenialReason.NON_NORMALIZED_UNICODE),
    (lambda path: "\\" in path, PathDenialReason.BACKSLASH),
    (lambda path: path.startswith("/"), PathDenialReason.ABSOLUTE_PATH),
    (lambda path: path.startswith("~"), PathDenialReason.HOME_DIRECTORY),
    (lambda path: DRIVE_PREFIX_PATTERN.match(path) is not None, PathDenialReason.DRIVE_PREFIX),
    (_has_parent_segment, PathDenialReason.PARENT_SEGMENT),
    (_has_current_segment, PathDenialReason.CURRENT_SEGMENT),
    (_has_empty_segment, PathDenialReason.EMPTY_SEGMENT),
    (_has_trailing_dot_or_space, PathDenialReason.TRAILING_DOT_OR_SPACE),
    (_has_alternate_data_stream, PathDenialReason.ALTERNATE_DATA_STREAM),
    (_has_disallowed_character, PathDenialReason.DISALLOWED_CHARACTER),
)


def find_escape_reason(path: str) -> PathDenialReason | None:
    """Find the first path trick that makes a repository-relative path unsafe.

    Args:
        path: Candidate path, expected to be relative to the repository root.

    Returns:
        The reason the path is rejected, or None when it has no path trick.
    """
    for is_rejected, reason in REJECTIONS:
        if is_rejected(path):
            return reason

    return None


def find_symlink_reason(path: str, checkout_directory: Path) -> PathDenialReason | None:
    """Reject paths that pass through a symlink or resolve outside the checkout.

    Args:
        path: Path already free of path tricks, relative to the checkout.
        checkout_directory: Directory the repository is checked out in.

    Returns:
        SYMLINK when any existing component is a symlink, OUTSIDE_REPOSITORY when the
        resolved path leaves the checkout, otherwise None.
    """
    current = checkout_directory

    for segment in PurePosixPath(path).parts:
        current = current / segment

        if current.is_symlink():
            return PathDenialReason.SYMLINK

    if not current.resolve().is_relative_to(checkout_directory.resolve()):
        return PathDenialReason.OUTSIDE_REPOSITORY

    return None
