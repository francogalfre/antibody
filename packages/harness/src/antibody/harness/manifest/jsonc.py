import re

COMMENT_OR_STRING_PATTERN = re.compile(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', re.DOTALL)
TRAILING_COMMA_PATTERN = re.compile(r'("(?:\\.|[^"\\])*")|,(\s*[}\]])')


def _keep_strings(match: re.Match[str]) -> str:
    return match.group(1) or ""


def _drop_trailing_comma(match: re.Match[str]) -> str:
    return match.group(1) or match.group(2)


def strip_jsonc(text: str) -> str:
    """Turn JSON with comments and trailing commas into plain JSON.

    Args:
        text: Content of a tsconfig-style file.

    Returns:
        The text without comments and without trailing commas, strings untouched.
    """
    without_comments = COMMENT_OR_STRING_PATTERN.sub(_keep_strings, text)

    return TRAILING_COMMA_PATTERN.sub(_drop_trailing_comma, without_comments)
