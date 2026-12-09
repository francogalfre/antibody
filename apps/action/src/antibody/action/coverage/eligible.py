from pathlib import PurePosixPath

from antibody.action.coverage.limits import COVERING_KINDS, REFERENCE_FOLDER_NAMES
from antibody.contracts.harness.schema import HarnessFile


def is_file_able_to_cover(harness_file: HarnessFile) -> bool:
    """Tell whether a harness file can count as covering a rule of the repository.

    Args:
        harness_file: A harness file of the checkout.

    Returns:
        True for instruction and rule files, hooks, linters, type checkers, boundary tools,
        check scripts and workflows. False for skills, commands and anything inside a
        reference folder, which hold documentation of a tool and not a rule of this repository.
    """
    folders = PurePosixPath(harness_file.path).parent.parts

    if any(folder in REFERENCE_FOLDER_NAMES for folder in folders):
        return False

    return harness_file.kind in COVERING_KINDS
