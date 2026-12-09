from collections import Counter
from collections.abc import Mapping
from pathlib import PurePosixPath

from antibody.contracts.finding.schema import Finding
from antibody.sources.grouping.limits import MAXIMUM_AFFECTED_DIRECTORIES


def list_finding_directories(
    finding: Finding, changed_paths_by_pull_request: Mapping[int, tuple[str, ...]]
) -> tuple[str, ...]:
    """List the folders a finding is about: its own file's folder, else its pull request's.

    Args:
        finding: One finding.
        changed_paths_by_pull_request: The files each pull request changed.

    Returns:
        The folders, repository relative. Files at the repository root give no folder.
    """
    if finding.path is not None:
        paths: tuple[str, ...] = (finding.path,)
    else:
        paths = changed_paths_by_pull_request.get(finding.pull_request_number, ())

    folders = (str(PurePosixPath(path).parent) for path in paths)

    return tuple(folder for folder in folders if folder != ".")


def infer_affected_directories(
    findings: tuple[Finding, ...], changed_paths_by_pull_request: Mapping[int, tuple[str, ...]]
) -> tuple[str, ...]:
    """Find the folders a recurring problem touches, so a rule can be scoped to them.

    Args:
        findings: The findings of one group.
        changed_paths_by_pull_request: The files each pull request changed, used for the
            findings that carry no file path of their own.

    Returns:
        The most common folders, most common first, capped to a small number.
    """
    counts = Counter(
        folder
        for finding in findings
        for folder in list_finding_directories(finding, changed_paths_by_pull_request)
    )
    ranked = sorted(counts, key=lambda folder: (-counts[folder], folder))

    return tuple(ranked[:MAXIMUM_AFFECTED_DIRECTORIES])
