import re
from pathlib import Path

from antibody.harness.allowlist.enums import PathDenialReason
from antibody.harness.allowlist.escape import find_escape_reason, find_symlink_reason
from antibody.harness.allowlist.patterns import FORBIDDEN_PATTERNS, WRITABLE_PATTERNS
from antibody.harness.allowlist.schema import PathVerdict


def _matches_any_pattern(patterns: tuple[str, ...], text: str) -> bool:
    return any(re.fullmatch(pattern, text) for pattern in patterns)


def _find_forbidden_reason(path: str) -> PathDenialReason | None:
    folded_path = path.casefold()

    for reason, patterns in FORBIDDEN_PATTERNS.items():
        if _matches_any_pattern(patterns, folded_path):
            return reason

    return None


def _deny(reason: PathDenialReason) -> PathVerdict:
    return PathVerdict(is_allowed=False, reason=reason)


def check_path(path: str) -> PathVerdict:
    """Decide whether Antibody may write a repository-relative path.

    Escape tricks are rejected first, then forbidden patterns (matched case-folded),
    then the path must match a writable pattern exactly.

    Args:
        path: Path relative to the repository root, with forward slashes.

    Returns:
        A verdict that is allowed, or denied with the specific reason.
    """
    escape_reason = find_escape_reason(path)

    if escape_reason is not None:
        return _deny(escape_reason)

    forbidden_reason = _find_forbidden_reason(path)

    if forbidden_reason is not None:
        return _deny(forbidden_reason)

    if not _matches_any_pattern(WRITABLE_PATTERNS, path):
        return _deny(PathDenialReason.NOT_WRITABLE)

    return PathVerdict(is_allowed=True)


def check_path_in_checkout(path: str, checkout_directory: Path) -> PathVerdict:
    """Run the pure path check, then reject symlinks and escapes on disk.

    The disk check and the later write are separate steps, so a symlink swapped in
    between would be missed. The caller must therefore write without following
    symlinks (for example with O_NOFOLLOW) inside a checkout nothing else modifies.

    Args:
        path: Path relative to the repository root, with forward slashes.
        checkout_directory: Directory the repository is checked out in.

    Returns:
        A verdict that is allowed, or denied with the specific reason.
    """
    verdict = check_path(path)

    if not verdict.is_allowed:
        return verdict

    symlink_reason = find_symlink_reason(path, checkout_directory)

    if symlink_reason is not None:
        return _deny(symlink_reason)

    return verdict
