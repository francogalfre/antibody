from pathlib import PurePosixPath

from antibody.ai.engineer.schema import RepositoryReader
from antibody.ai.shared.dead.patterns import RULE_FILE_SUFFIXES
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import Patch


def list_rule_files(reader: RepositoryReader, patch: Patch, directory: str) -> tuple[str, ...]:
    """List the non-empty rule files of a directory, as the patch would leave it.

    Args:
        reader: The repository reader of the run.
        patch: The patch that may add or delete rule files.
        directory: Repository-relative directory.

    Returns:
        The YAML files under the directory, the patch's files included and its deletions removed.
    """
    prefix = f"{directory}/"
    deleted = {file.path for file in patch.files if file.action is PatchAction.DELETE}
    written = {
        file.path
        for file in patch.files
        if file.action is not PatchAction.DELETE and (file.content or "").strip()
    }
    blanked = {file.path for file in patch.files} - written - deleted

    paths = (*reader.list_files(directory), *written)

    return tuple(
        dict.fromkeys(
            path
            for path in paths
            if path.startswith(prefix)
            and path not in deleted
            and path not in blanked
            and PurePosixPath(path).suffix in RULE_FILE_SUFFIXES
        )
    )
