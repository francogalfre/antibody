import posixpath

from antibody.ai.engineer.schema import RepositoryReader
from antibody.ai.shared.dead.messages import MISSING_IMPORT_REASON
from antibody.ai.shared.dead.patterns import (
    ESLINT_CONFIGURATION_PATTERN,
    REFERENCE_SUFFIX_PROBES,
    RELATIVE_REFERENCE_PATTERN,
)
from antibody.contracts.patch.schema import Patch, PatchFile


def does_reference_exist(reader: RepositoryReader, patch: Patch, resolved: str) -> bool:
    """Tell whether a referenced path exists in the repository or in the patch, with probes."""
    patched_paths = {file.path for file in patch.files}

    for suffix in REFERENCE_SUFFIX_PROBES:
        candidate = f"{resolved}{suffix}"

        if candidate in patched_paths or reader.read_file(candidate) is not None:
            return True

    return bool(reader.list_files(resolved)) or any(
        path.startswith(f"{resolved}/") for path in patched_paths
    )


def find_missing_import_problem(
    reader: RepositoryReader, patch: Patch, file: PatchFile
) -> str | None:
    """Find a relative import of an ESLint configuration that points at nothing.

    Args:
        reader: The repository reader of the run.
        patch: The patch the file belongs to.
        file: One written file of the patch.

    Returns:
        A fixed sentence naming the first missing reference, or None.
    """
    if ESLINT_CONFIGURATION_PATTERN.fullmatch(posixpath.basename(file.path)) is None:
        return None

    base_directory = posixpath.dirname(file.path)

    for reference in RELATIVE_REFERENCE_PATTERN.findall(file.content or ""):
        resolved = posixpath.normpath(posixpath.join(base_directory, reference))

        if not does_reference_exist(reader, patch, resolved):
            return MISSING_IMPORT_REASON.format(path=file.path, reference=reference)

    return None
