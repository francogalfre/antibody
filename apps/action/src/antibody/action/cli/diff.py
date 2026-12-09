from difflib import unified_diff

NEW_FILE_SIDE = "/dev/null"


def render_unified_diff(path: str, before: str | None, after: str | None) -> str:
    """Render the unified diff of one file, where None means the file does not exist.

    Args:
        path: Repository-relative path of the file.
        before: The text in the checkout, or None when the file is new.
        after: The proposed text, or None when the file is deleted.

    Returns:
        The diff lines joined by newlines, empty when nothing changes.
    """
    old_side = NEW_FILE_SIDE if before is None else f"a/{path}"
    new_side = NEW_FILE_SIDE if after is None else f"b/{path}"
    lines = unified_diff(
        (before or "").splitlines(),
        (after or "").splitlines(),
        fromfile=old_side,
        tofile=new_side,
        lineterm="",
    )

    return "\n".join(lines)
