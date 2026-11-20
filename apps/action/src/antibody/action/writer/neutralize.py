import re

from antibody.action.writer.limits import GITHUB_URL_PREFIX, LINK_REMOVED_TEXT, MENTION_BREAK
from antibody.action.writer.patterns import (
    BACKTICK_RUN_PATTERN,
    IMAGE_PATTERN,
    INVISIBLE_CHARACTER_PATTERN,
    URL_PATTERN,
)

HTML_ESCAPES = (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"))


def strip_invisible_characters(text: str) -> str:
    """Remove control, bidirectional and zero-width characters, keeping newlines and tabs."""
    return INVISIBLE_CHARACTER_PATTERN.sub("", text)


def escape_html(text: str) -> str:
    """Escape `&`, `<` and `>` so model text can never open a tag or an entity."""
    for character, escaped in HTML_ESCAPES:
        text = text.replace(character, escaped)

    return text


def keep_only_repository_url(match: re.Match[str], allowed_prefix: str) -> str:
    """Keep a url that points inside this repository on github.com, drop every other one."""
    if match.group(0).casefold().startswith(allowed_prefix.casefold()):
        return match.group(0)

    return LINK_REMOVED_TEXT


def neutralize_text(text: str, repository: str) -> str:
    """Make model-written text safe to publish.

    Args:
        text: Text written by a model.
        repository: The repository as `owner/name`. Only urls inside it survive.

    Returns:
        The text without invisible characters, images, foreign urls and live mentions,
        with `&`, `<` and `>` escaped.
    """
    allowed_prefix = f"{GITHUB_URL_PREFIX}{repository}/"

    visible = strip_invisible_characters(text)
    without_images = IMAGE_PATTERN.sub(LINK_REMOVED_TEXT, visible)
    without_foreign_urls = URL_PATTERN.sub(
        lambda match: keep_only_repository_url(match, allowed_prefix), without_images
    )

    return escape_html(without_foreign_urls).replace("@", MENTION_BREAK)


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
