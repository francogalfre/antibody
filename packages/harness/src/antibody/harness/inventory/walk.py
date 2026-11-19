import os
from collections.abc import Iterator
from pathlib import Path

from antibody.harness.inventory.patterns import SKIPPED_DIRECTORY_NAMES


def list_relative_file_paths(checkout_directory: Path) -> Iterator[str]:
    """List the files of a checkout in sorted order, skipping vendored folders.

    Args:
        checkout_directory: Directory the repository is checked out in.

    Returns:
        Forward-slash paths relative to the checkout. Directory symlinks are not followed.
    """
    for directory, directory_names, file_names in os.walk(checkout_directory, followlinks=False):
        directory_names[:] = sorted(
            name for name in directory_names if name not in SKIPPED_DIRECTORY_NAMES
        )
        relative_directory = Path(directory).relative_to(checkout_directory)

        for file_name in sorted(file_names):
            yield (relative_directory / file_name).as_posix()
