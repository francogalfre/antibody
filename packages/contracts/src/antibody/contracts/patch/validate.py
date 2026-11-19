from antibody.contracts.patch.messages import UNSAFE_CHARACTER_MESSAGE
from antibody.contracts.patch.patterns import UNSAFE_CHARACTER_PATTERN


def reject_unsafe_characters(text: str) -> str:
    """Reject control, newline, bidirectional and zero-width characters.

    Args:
        text: A single-line text such as a title or a path.

    Returns:
        The same text when it is clean.

    Raises:
        ValueError: When the text contains an unsafe character.
    """
    if UNSAFE_CHARACTER_PATTERN.search(text) is not None:
        raise ValueError(UNSAFE_CHARACTER_MESSAGE)

    return text
