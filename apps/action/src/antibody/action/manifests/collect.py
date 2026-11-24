from pathlib import Path, PurePosixPath

from antibody.action.manifests.limits import MAXIMUM_DEPENDENCY_NAMES, MAXIMUM_MANIFESTS_READ
from antibody.action.manifests.readers import READERS_BY_FILE_NAME, READERS_BY_SUFFIX, NameReader
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.inventory.walk import list_relative_file_paths


def find_reader(relative_path: str) -> NameReader | None:
    """Pick the reader of a manifest by its file name.

    Args:
        relative_path: Path relative to the checkout.

    Returns:
        The reader, or None when the file is not a manifest.
    """
    path = PurePosixPath(relative_path)

    return READERS_BY_FILE_NAME.get(path.name) or READERS_BY_SUFFIX.get(path.suffix)


def list_manifest_paths(checkout_directory: Path) -> tuple[str, ...]:
    """List the manifests of a checkout, up to the read cap.

    Args:
        checkout_directory: Directory the repository is checked out in.

    Returns:
        Relative paths in sorted order.
    """
    paths = (path for path in list_relative_file_paths(checkout_directory) if find_reader(path))

    return tuple(path for _, path in zip(range(MAXIMUM_MANIFESTS_READ), paths, strict=False))


def collect_dependency_names(checkout_directory: Path) -> frozenset[str]:
    """Collect the dependency names of every manifest of a checkout.

    Args:
        checkout_directory: Directory the repository is checked out in.

    Returns:
        The names as written in the manifests, at most the name cap. Symlinked, oversized and
        invalid manifests add nothing.
    """
    names: set[str] = set()

    for relative_path in list_manifest_paths(checkout_directory):
        read_names = find_reader(relative_path)
        text = read_regular_text_file(checkout_directory, relative_path)

        if read_names is None or text is None:
            continue

        names |= read_names(text)

    return frozenset(sorted(names)[:MAXIMUM_DEPENDENCY_NAMES])
