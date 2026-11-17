import re

from antibody.contracts.harness.enums import HarnessFileKind
from antibody.harness.inventory.patterns import KIND_PATTERNS


def find_harness_file_kind(relative_path: str) -> HarnessFileKind | None:
    """Classify a repository-relative path as a kind of harness file.

    Args:
        relative_path: Path relative to the repository root, with forward slashes.

    Returns:
        The kind of harness file, or None when the path is not a harness file.
    """
    for pattern, kind in KIND_PATTERNS:
        if re.fullmatch(pattern, relative_path):
            return kind

    return None
