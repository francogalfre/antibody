from pathlib import PurePosixPath


def is_same_folder(first_path: str | None, second_path: str | None) -> bool:
    """Tell whether two findings point at files in the same folder.

    Args:
        first_path: A repository-relative path, or None.
        second_path: A repository-relative path, or None.

    Returns:
        True only when both paths exist and share their parent folder.
    """
    if first_path is None or second_path is None:
        return False

    return PurePosixPath(first_path).parent == PurePosixPath(second_path).parent
