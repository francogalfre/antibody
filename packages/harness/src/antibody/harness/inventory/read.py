from pathlib import Path

from antibody.harness.allowlist.escape import find_symlink_reason
from antibody.harness.inventory.limits import MAXIMUM_HARNESS_FILE_SIZE_IN_BYTES


def read_regular_text_file(checkout_directory: Path, relative_path: str) -> str | None:
    """Read a text file that is neither a symlink nor oversized.

    Args:
        checkout_directory: Directory the repository is checked out in.
        relative_path: Path relative to the checkout, with forward slashes.

    Returns:
        The text content, or None when the file is a symlink, escapes the checkout
        is missing or is larger than the size limit.
    """
    if find_symlink_reason(relative_path, checkout_directory) is not None:
        return None

    path = checkout_directory / relative_path

    if not path.is_file():
        return None

    if path.stat().st_size > MAXIMUM_HARNESS_FILE_SIZE_IN_BYTES:
        return None

    return path.read_text(encoding="utf-8", errors="replace")
