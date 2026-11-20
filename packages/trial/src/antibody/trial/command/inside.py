from pathlib import Path


def is_path_inside_directory(path: Path, directory: Path) -> bool:
    """Tell whether a path, once resolved, is the directory or lives under it.

    Args:
        path: Path to test.
        directory: Directory that must contain it.

    Returns:
        True when the resolved path is inside the resolved directory.
    """
    return path.resolve().is_relative_to(directory.resolve())
