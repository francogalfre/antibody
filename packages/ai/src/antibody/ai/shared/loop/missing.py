from antibody.ai.engineer.paths import MEMORY_PATH
from antibody.ai.engineer.schema import RepositoryReader
from antibody.ai.shared.loop.patterns import CURRENT_DIRECTORY_PREFIX, PATH_REFERENCE_PATTERN
from antibody.ai.shared.loop.reasons import MISSING_REFERENCE_DROP_REASON
from antibody.contracts.patch.schema import Patch


def collect_patch_texts(patch: Patch) -> tuple[str, ...]:
    """Collect the texts of a patch that may name file paths, memory included.

    Args:
        patch: The patch to read.

    Returns:
        The texts, the memory file content included.
    """
    memory_contents = tuple(file.content or "" for file in patch.files if file.path == MEMORY_PATH)

    return (patch.title, patch.summary, patch.reasoning, *memory_contents)


def find_referenced_paths(patch: Patch) -> tuple[str, ...]:
    """List the distinct file paths the patch text mentions, without a leading ./.

    Args:
        patch: The patch to read.

    Returns:
        The mentioned paths in order of first mention.
    """
    mentions = (
        mention.removeprefix(CURRENT_DIRECTORY_PREFIX)
        for text in collect_patch_texts(patch)
        for mention in PATH_REFERENCE_PATTERN.findall(text)
    )

    return tuple(dict.fromkeys(mentions))


def find_missing_paths(reader: RepositoryReader, patch: Patch) -> tuple[str, ...]:
    """List the mentioned paths that exist neither in the repository nor in the patch.

    Args:
        reader: The repository reader of the run, which never leaves the checkout.
        patch: The patch to check.

    Returns:
        The missing paths in order of first mention.
    """
    patched_paths = {file.path for file in patch.files}

    return tuple(
        path
        for path in find_referenced_paths(patch)
        if path not in patched_paths and reader.read_file(path) is None
    )


def find_missing_reference_reason(reader: RepositoryReader, patch: Patch) -> str | None:
    """Explain which mentioned paths do not exist, so the engineer can fix the text or add them.

    Args:
        reader: The repository reader of the run.
        patch: The patch to check.

    Returns:
        A fixed sentence that names the missing paths, or None when every mention exists.
    """
    missing_paths = find_missing_paths(reader, patch)

    if not missing_paths:
        return None

    return MISSING_REFERENCE_DROP_REASON.format(paths=", ".join(missing_paths))
