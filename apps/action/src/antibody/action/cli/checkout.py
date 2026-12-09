from pathlib import Path


def read_checkout_text(checkout_directory: Path, path: str) -> str | None:
    """Read a file of the checkout as text.

    Args:
        checkout_directory: The root of the checkout.
        path: Repository-relative path.

    Returns:
        The text, or None when the file is missing, unreadable as text or outside the checkout.
    """
    file_path = (checkout_directory / path).resolve()

    if not file_path.is_relative_to(checkout_directory.resolve()) or not file_path.is_file():
        return None

    try:
        return file_path.read_text(encoding="utf-8")

    except UnicodeDecodeError:
        return None
