import json


def remove_stray_quoting(content: str | None) -> str | None:
    """Undo the quoting some models wrap around file text.

    Args:
        content: The proposed file text, or None for a delete.

    Returns:
        The decoded text when the whole content is one JSON string literal, the text without
        its leading quote when that quote is never closed, and the content as it is otherwise.
    """
    if content is None or not content.startswith('"'):
        return content

    try:
        decoded = json.loads(content)

    except json.JSONDecodeError:
        decoded = None

    if isinstance(decoded, str):
        return decoded

    if content.count('"') % 2 == 1:
        return content[1:]

    return content
