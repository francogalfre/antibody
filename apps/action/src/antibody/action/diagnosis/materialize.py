from pathlib import Path, PurePosixPath

from antibody.action.diagnosis.limits import MANIFEST_FILE_NAMES, TREE_PATHS_MAX_COUNT
from antibody.github.client.schema import GitHubClient
from antibody.harness.allowlist.escape import find_escape_reason
from antibody.harness.inventory.classify import find_harness_file_kind


def needs_content(path: str) -> bool:
    """Tell whether the audit reads the text of a path: harness files and manifests."""
    is_manifest = PurePosixPath(path).name in MANIFEST_FILE_NAMES

    return is_manifest or find_harness_file_kind(path) is not None


async def materialize_repository(client: GitHubClient, repository: str, directory: Path) -> None:
    """Rebuild the default branch tree in a folder, reading only the files the audit needs.

    Other files are created empty, so tool detection by marker files still works.
    """
    paths = await client.list_default_branch_paths(repository)

    for path in paths[:TREE_PATHS_MAX_COUNT]:
        if find_escape_reason(path) is not None:
            continue

        target = directory / path
        target.parent.mkdir(parents=True, exist_ok=True)

        text = await client.read_file_text(repository, path) if needs_content(path) else ""
        target.write_text(text or "", encoding="utf-8")
