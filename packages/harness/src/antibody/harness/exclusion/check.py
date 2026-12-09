from antibody.harness.exclusion.patterns import EXCLUDED_DIRECTORY_NAMES, EXCLUDED_PATH_PATTERNS


def is_directory_name_excluded(directory_name: str) -> bool:
    """Tell whether a folder name is never part of the repository's own harness.

    Args:
        directory_name: Name of one folder, without its parents.

    Returns:
        True for dependency, generated, vendored and fixture folders.
    """
    return directory_name in EXCLUDED_DIRECTORY_NAMES


def is_path_excluded(relative_path: str) -> bool:
    """Tell whether a file is a copy, fixture or vendored file rather than the repository's own.

    Args:
        relative_path: Path relative to the repository root, with forward slashes.

    Returns:
        True when a folder of the path is excluded or the path matches an exclusion pattern.
        Skill files stay included, but their support folders and instruction copies do not.
    """
    folder_names = relative_path.split("/")[:-1]

    if any(is_directory_name_excluded(name) for name in folder_names):
        return True

    return any(pattern.fullmatch(relative_path) for pattern in EXCLUDED_PATH_PATTERNS)
