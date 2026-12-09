import os
from collections.abc import Iterator
from pathlib import Path

from antibody.harness.exclusion.check import is_directory_name_excluded, is_path_excluded


def list_relative_file_paths(checkout_directory: Path) -> Iterator[str]:
    """List the files of a checkout in sorted order, skipping excluded folders and files.

    Args:
        checkout_directory: Directory the repository is checked out in.

    Returns:
        Forward-slash paths relative to the checkout. Directory symlinks are not followed.
        Fixtures, vendored code, dependencies and skill support files are left out.
    """
    for directory, directory_names, file_names in os.walk(checkout_directory, followlinks=False):
        directory_names[:] = sorted(
            name for name in directory_names if not is_directory_name_excluded(name)
        )
        relative_directory = Path(directory).relative_to(checkout_directory)

        for file_name in sorted(file_names):
            relative_path = (relative_directory / file_name).as_posix()

            if not is_path_excluded(relative_path):
                yield relative_path
