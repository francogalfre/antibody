from pydantic import ValidationError

from antibody.ai.engineer.messages import ESCAPED_CONTENT_MESSAGE, INVALID_FILE_ARGUMENTS_MESSAGE
from antibody.contracts.patch.enums import PatchAction
from antibody.contracts.patch.schema import PatchFile


def is_escaped_content(content: str) -> bool:
    """Tell whether file text arrived as a quoted string, with or without escaped line breaks.

    Args:
        content: The proposed file text.

    Returns:
        True when it opens with a quote that nothing closes, or is a quoted single line of
        literal backslash-n sequences.
    """
    is_quoted = content.startswith('"') and content.endswith('"')
    has_escaped_breaks = "\\n" in content and "\n" not in content
    has_unclosed_quote = content.startswith('"') and content.count('"') % 2 == 1

    return (is_quoted and has_escaped_breaks) or has_unclosed_quote


def compose_patch_file(
    path: str, action: PatchAction, content: str | None, reason: str
) -> PatchFile | str:
    """Build a file change from the arguments of the write tool.

    Args:
        path: Repository-relative path.
        action: Create, replace or delete.
        content: The full new text, absent for delete.
        reason: Why the file changes.

    Returns:
        The file change, or one sentence saying exactly what is wrong with the arguments.
    """
    if content is not None and is_escaped_content(content):
        return INVALID_FILE_ARGUMENTS_MESSAGE.format(details=ESCAPED_CONTENT_MESSAGE)

    try:
        return PatchFile(path=path, action=action, content=content, reason=reason)

    except ValidationError as error:
        details = "; ".join(
            f"{'.'.join(str(part) for part in detail['loc']) or 'file change'}: {detail['msg']}"
            for detail in error.errors()
        )

        return INVALID_FILE_ARGUMENTS_MESSAGE.format(details=details)
