from pathlib import Path

from antibody.contracts.harness.schema import HarnessFile
from antibody.harness.inventory.classify import find_harness_file_kind
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.inventory.walk import list_relative_file_paths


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

    for relative_path in list_relative_file_paths(checkout_directory):
        kind = find_harness_file_kind(relative_path)

        if kind is None:
            continue

        content = read_regular_text_file(checkout_directory, relative_path)

        if content is None:
            continue

        harness_files.append(HarnessFile(path=relative_path, kind=kind, content=content))

    return tuple(harness_files)
