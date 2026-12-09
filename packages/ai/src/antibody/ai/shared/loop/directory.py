from antibody.ai.engineer.paths import ANTIBODY_DIRECTORY_PREFIX, MEMORY_PATH
from antibody.contracts.patch.schema import Patch


def is_antibody_directory_write(patch: Patch) -> bool:
    """Tell whether a patch writes under .antibody/ other than the memory file.

    Only the pipeline writes the state file, and the memory file is the only engineer file there.

    Args:
        patch: The patch to check.

    Returns:
        True when a file under .antibody/ other than the memory file is in the patch.
    """
    return any(
        file.path.startswith(ANTIBODY_DIRECTORY_PREFIX) and file.path != MEMORY_PATH
        for file in patch.files
    )
