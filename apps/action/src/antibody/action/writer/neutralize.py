import re

from antibody.action.writer.limits import (
    GITHUB_URL_PREFIX,
    ISSUE_REFERENCE_BREAK,
    LINK_REMOVED_TEXT,
    MENTION_BREAK,
)
from antibody.action.writer.patterns import (
    BACKTICK_RUN_PATTERN,
    ENTITY_AMPERSAND_PATTERN,
    ESCAPED_BACKTICK_PATTERN,
    IMAGE_PATTERN,
    INVISIBLE_CHARACTER_PATTERN,
    ISSUE_REFERENCE_PATTERN,
    LEADING_MARKDOWN_PATTERN,
    URL_PATTERN,
)


def strip_invisible_characters(text: str) -> str:
    """Remove control, bidirectional and zero-width characters, keeping newlines and tabs."""
    return INVISIBLE_CHARACTER_PATTERN.sub("", text)


def keep_only_repository_url(match: re.Match[str], allowed_prefix: str) -> str:
    """Keep a url that points inside this repository on github.com, drop every other one."""
    if match.group(0).casefold().startswith(allowed_prefix.casefold()):
        return match.group(0)

    return LINK_REMOVED_TEXT


def find_code_spans(text: str) -> list[tuple[int, int]]:
    """Find the balanced backtick code spans of one line, the way markdown reads them.

    Args:
        text: One line of text with no backslash before a backtick.

    Returns:
        The start and end offsets of each span, fences included.
    """
    runs = list(BACKTICK_RUN_PATTERN.finditer(text))
    spans: list[tuple[int, int]] = []
    index = 0

    while index < len(runs):
        opening = runs[index]
        closing_index = next(
            (
                later
                for later in range(index + 1, len(runs))
                if len(runs[later].group(0)) == len(opening.group(0))
            ),
            None,
        )

        if closing_index is None:
            index += 1
            continue

        spans.append((opening.start(), runs[closing_index].end()))
        index = closing_index + 1

    return spans


def escape_prose(text: str) -> str:
    """Make text outside code spans inert: no tags, entities, mentions or issue links."""
    escaped = ENTITY_AMPERSAND_PATTERN.sub("&amp;", text)
    escaped = escaped.replace("<", "&lt;").replace(">", "&gt;")
    escaped = ISSUE_REFERENCE_PATTERN.sub(f"#{ISSUE_REFERENCE_BREAK}", escaped)

    return escaped.replace("`", "").replace("@", MENTION_BREAK)


def escape_outside_code_spans(text: str) -> str:
    """Escape every part of a line except its balanced code spans, which stay as written."""
    pieces: list[str] = []
    position = 0

    for start, end in find_code_spans(text):
        pieces.append(escape_prose(text[position:start]))
        pieces.append(text[start:end])
        position = end

    pieces.append(escape_prose(text[position:]))

    return "".join(pieces)


def neutralize_text(text: str, repository: str) -> str:
    """Make model-written text safe to publish as one line of markdown.

    Args:
        text: Text written by a model.
        repository: The repository as `owner/name`. Only urls inside it survive.

    Returns:
        One line without invisible characters, images, foreign urls, live mentions, issue
        links, raw tags or leading markdown syntax. Balanced code spans are kept as written,
        so `&&` inside backticks stays `&&`.
    """
    allowed_prefix = f"{GITHUB_URL_PREFIX}{repository}/"

    one_line = " ".join(strip_invisible_characters(text).split())
    without_backslashes = ESCAPED_BACKTICK_PATTERN.sub("", one_line)
    without_images = IMAGE_PATTERN.sub(LINK_REMOVED_TEXT, without_backslashes)
    without_foreign_urls = URL_PATTERN.sub(
        lambda match: keep_only_repository_url(match, allowed_prefix), without_images
    )
    escaped = escape_outside_code_spans(without_foreign_urls)

    return LEADING_MARKDOWN_PATTERN.sub("\\\\", escaped)


def render_code_span(text: str) -> str:
    """Wrap text in a code span that backticks inside the text cannot close.

    Args:
        text: A path or command, written by a model.

    Returns:
        A markdown code span on one line, with a fence longer than any backtick run inside.
    """
    single_line = " ".join(strip_invisible_characters(text).split())
    longest_run = max((len(run) for run in BACKTICK_RUN_PATTERN.findall(single_line)), default=0)
    fence = "`" * (longest_run + 1)
    padding = " " if single_line.startswith("`") or single_line.endswith("`") else ""

    return f"{fence}{padding}{single_line}{padding}{fence}"
