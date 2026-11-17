import os
from collections.abc import Iterator
from pathlib import Path

from antibody.contracts.harness.schema import HarnessFile
from antibody.harness.allowlist.escape import find_symlink_reason
from antibody.harness.inventory.classify import find_harness_file_kind
from antibody.harness.inventory.limits import MAXIMUM_HARNESS_FILE_SIZE_IN_BYTES
from antibody.harness.inventory.patterns import SKIPPED_DIRECTORY_NAMES


def _walk_relative_file_paths(checkout_directory: Path) -> Iterator[str]:
    for directory, directory_names, file_names in os.walk(checkout_directory, followlinks=False):
        directory_names[:] = sorted(
            name for name in directory_names if name not in SKIPPED_DIRECTORY_NAMES
        )
        relative_directory = Path(directory).relative_to(checkout_directory)

        for file_name in sorted(file_names):
            yield (relative_directory / file_name).as_posix()


def _is_readable_harness_file(relative_path: str, checkout_directory: Path) -> bool:
    if find_symlink_reason(relative_path, checkout_directory) is not None:
        return False

    size_in_bytes = (checkout_directory / relative_path).stat().st_size

    return size_in_bytes <= MAXIMUM_HARNESS_FILE_SIZE_IN_BYTES


def scan_harness_files(checkout_directory: Path) -> tuple[HarnessFile, ...]:
    """List and read the harness files present in a checkout.

    Symlinks, and files that resolve outside the checkout, are never followed or read.
    Files larger than the size limit are skipped.

    Args:
        checkout_directory: Directory the repository is checked out in.

    Returns:
        Harness files sorted by path, with their text content.
    """
    harness_files: list[HarnessFile] = []

    for relative_path in _walk_relative_file_paths(checkout_directory):
        kind = find_harness_file_kind(relative_path)

        if kind is None or not _is_readable_harness_file(relative_path, checkout_directory):
            continue

        content = (checkout_directory / relative_path).read_text(encoding="utf-8", errors="replace")
        harness_files.append(HarnessFile(path=relative_path, kind=kind, content=content))

    return tuple(harness_files)
