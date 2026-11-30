import re

INVISIBLE_CHARACTER_PATTERN = re.compile(
    "[\\x00-\\x08\\x0b-\\x1f\\x7f-\\x9f\\u061c\\u180e\\u200b-\\u200f"
    "\\u2028-\\u202e\\u2060-\\u2069\\ufeff]"
)
IMAGE_PATTERN = re.compile(r"!\[[^\]]*\]\([^)]*\)")
URL_PATTERN = re.compile(
    r"(?:[A-Za-z][A-Za-z0-9+.-]*:)?//[^\s<>()\[\]\"'`]+"
    r"|www\.[^\s<>()\[\]\"'`]*"
    r"|(?:javascript|vbscript|data|file|ftp)\s*:[^\s<>()\[\]\"'`]*",
    re.IGNORECASE,
)
BACKTICK_RUN_PATTERN = re.compile(r"`+")
ESCAPED_BACKTICK_PATTERN = re.compile(r"\\+(?=`)")
ENTITY_AMPERSAND_PATTERN = re.compile(r"&(?=#?\w+;)")
ISSUE_REFERENCE_PATTERN = re.compile(r"(?<![&;])#(?=\d)")
LEADING_MARKDOWN_PATTERN = re.compile(r"^(?=[#>*+\-=|~]|\d+[.)])")
SENTENCE_BOUNDARY_PATTERN = re.compile(r"(?<=[.!?])\s+")
