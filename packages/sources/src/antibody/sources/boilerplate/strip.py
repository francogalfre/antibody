import html
import re

from antibody.sources.boilerplate.limits import MAXIMUM_BODY_LENGTH_IN_CHARACTERS
from antibody.sources.boilerplate.patterns import (
    BLANK_LINES_PATTERN,
    HORIZONTAL_RULE_PATTERN,
    HTML_COMMENT_PATTERN,
    HTML_TAG_PATTERN,
    IMAGE_PATTERN,
    INNERMOST_DETAILS_PATTERN,
    LEGACY_SEVERITY_HEADER_PATTERN,
    LINKED_BADGE_PATTERN,
    PICTURE_PATTERN,
    SEVERITY_HEADER_PATTERN,
    SIGNATURE_PATTERN,
    SUBSCRIPT_PATTERN,
)

MARKUP_PATTERNS = (
    HTML_COMMENT_PATTERN,
    PICTURE_PATTERN,
    SUBSCRIPT_PATTERN,
    LINKED_BADGE_PATTERN,
    IMAGE_PATTERN,
)
HEADER_AND_SIGNATURE_PATTERNS = (
    SEVERITY_HEADER_PATTERN,
    LEGACY_SEVERITY_HEADER_PATTERN,
    HORIZONTAL_RULE_PATTERN,
    SIGNATURE_PATTERN,
)


def remove_details_blocks(text: str) -> str:
    """Remove collapsed `<details>` blocks, innermost first so nesting is handled.

    Args:
        text: A comment body.

    Returns:
        The body without any collapsed block.
    """
    previous = ""

    while previous != text:
        previous = text
        text = INNERMOST_DETAILS_PATTERN.sub("", text)

    return text


def remove_patterns(text: str, patterns: tuple[re.Pattern[str], ...]) -> str:
    """Remove every match of every pattern, in order.

    Args:
        text: A comment body.
        patterns: The patterns to remove.

    Returns:
        The body without the matches.
    """
    for pattern in patterns:
        text = pattern.sub("", text)

    return text


def trim_body(text: str) -> str:
    """Collapse blank lines, trim the edges and truncate to the body limit.

    Args:
        text: A comment body.

    Returns:
        The trimmed body.
    """
    collapsed = BLANK_LINES_PATTERN.sub("\n\n", text).strip()
    return collapsed[:MAXIMUM_BODY_LENGTH_IN_CHARACTERS].rstrip()


def strip_boilerplate(text: str) -> str:
    """Reduce a bot or human comment to the actual complaint.

    Removes collapsed details, HTML comments, badges and images, severity headers,
    rules and signatures, decodes HTML entities, then truncates the body.

    Args:
        text: A raw comment body.

    Returns:
        The cleaned, trimmed and truncated body. It is empty when nothing was left.
    """
    text = remove_details_blocks(text)
    text = remove_patterns(text, MARKUP_PATTERNS)
    text = html.unescape(HTML_TAG_PATTERN.sub("", text))
    text = remove_patterns(text, HEADER_AND_SIGNATURE_PATTERNS)

    return trim_body(text)
