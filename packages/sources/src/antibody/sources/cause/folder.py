from pathlib import PurePosixPath

from antibody.contracts.finding.schema import Finding

HIDDEN_FOLDER_PREFIX = "."


def find_instruction_scope(path: str) -> PurePosixPath | None:
    """Find the folder an instruction file applies to.

    Args:
        path: A repository-relative path of a harness file.

    Returns:
        The folder holding the file, or None for root files and hidden folders such as
        `.claude`, which apply to the whole repository.
    """
    file_path = PurePosixPath(path)
    folder = file_path.parent

    if folder == PurePosixPath(".") or file_path.parts[0].startswith(HIDDEN_FOLDER_PREFIX):
        return None

    return folder


def is_scope_far_from_findings(scope: PurePosixPath, findings: tuple[Finding, ...]) -> bool:
    """Tell whether most findings with a path sit outside a folder.

    Args:
        scope: The folder an instruction applies to.
        findings: The findings of a group.

    Returns:
        True when at least half of the findings that carry a path are outside the folder.
        False when no finding carries a path, since there is nothing to compare.
    """
    paths = [PurePosixPath(finding.path) for finding in findings if finding.path is not None]

    if not paths:
        return False

    outside = sum(1 for path in paths if not path.is_relative_to(scope))

    return outside * 2 >= len(paths)
