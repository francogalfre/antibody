from antibody.sources.grouping.patterns import (
    DISALLOWED_CHARACTER_PATTERN,
    HTML_TAG_PATTERN,
    INSTRUCTION_SHAPED_PATTERN,
    MARKDOWN_LINK_PATTERN,
    URL_PATTERN,
    WHITESPACE_PATTERN,
)


def is_instruction_shaped(text: str) -> bool:
    """Tell whether text reads like a command to an agent rather than a description.

    Args:
        text: A sentence taken from a comment or a reader label.

    Returns:
        True when it matches a phrase an injection would use.
    """
    return INSTRUCTION_SHAPED_PATTERN.search(text) is not None


def sanitize_label_text(text: str) -> str:
    """Reduce text to a conservative character set fit for a group title.

    Args:
        text: Text written by someone outside the repository.

    Returns:
        The text without links, URLs, HTML, markdown, backticks or control characters, and
        with only letters, digits, spaces and basic punctuation left.
    """
    without_links = MARKDOWN_LINK_PATTERN.sub(r"\1", text)
    without_urls = URL_PATTERN.sub(" ", without_links)
    without_tags = HTML_TAG_PATTERN.sub(" ", without_urls)
    allowed = DISALLOWED_CHARACTER_PATTERN.sub(" ", without_tags)

    return WHITESPACE_PATTERN.sub(" ", allowed).strip()
