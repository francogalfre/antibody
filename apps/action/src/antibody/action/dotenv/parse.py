from antibody.action.dotenv.syntax import (
    ASSIGNMENT_SEPARATOR,
    COMMENT_PREFIX,
    EXPORT_PREFIX,
    MINIMUM_QUOTED_LENGTH,
    QUOTE_CHARACTERS,
)


def strip_matching_quotes(text: str) -> str:
    """Remove one pair of surrounding quotes.

    Args:
        text: A value as written after the equals sign.

    Returns:
        The text without its surrounding quotes, when both ends have the same quote.
    """
    if len(text) >= MINIMUM_QUOTED_LENGTH and text[0] == text[-1] and text[0] in QUOTE_CHARACTERS:
        return text[1:-1]

    return text


def parse_dotenv_line(line: str) -> tuple[str, str] | None:
    """Read one KEY=value line.

    Args:
        line: One line of a dotenv file.

    Returns:
        The name and the value, or None for a blank line, a comment or a line without a name.
    """
    stripped = line.strip().removeprefix(EXPORT_PREFIX)

    if not stripped or stripped.startswith(COMMENT_PREFIX):
        return None

    name, separator, value = stripped.partition(ASSIGNMENT_SEPARATOR)

    if not separator or not name.strip():
        return None

    return name.strip(), strip_matching_quotes(value.strip())


def parse_dotenv_text(text: str) -> dict[str, str]:
    """Read every assignment of a dotenv file.

    Args:
        text: The content of the file.

    Returns:
        The variables in file order. A later line wins over an earlier one.
    """
    assignments = [parse_dotenv_line(line) for line in text.splitlines()]

    return dict(item for item in assignments if item is not None)
