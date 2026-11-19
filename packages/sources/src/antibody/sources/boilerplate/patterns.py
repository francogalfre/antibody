import re

HTML_COMMENT_PATTERN = re.compile(r"<!--.*?-->", re.DOTALL)
INNERMOST_DETAILS_PATTERN = re.compile(
    r"<details\b(?:(?!<details\b).)*?</details>", re.DOTALL | re.IGNORECASE
)
PICTURE_PATTERN = re.compile(r"<picture\b.*?</picture>", re.DOTALL | re.IGNORECASE)
SUBSCRIPT_PATTERN = re.compile(r"<(sub|sup)\b[^>]*>.*?</\1>", re.DOTALL | re.IGNORECASE)
HTML_TAG_PATTERN = re.compile(r"</?[a-zA-Z][^>]*>")
LINKED_BADGE_PATTERN = re.compile(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)")
IMAGE_PATTERN = re.compile(r"!\[[^\]]*\]\([^)]*\)")
SEVERITY_HEADER_PATTERN = re.compile(
    r"^\*\*[^*\n]+\*\*(?:\s*·\s*\*\*[^*\n]+\*\*)+\s*$", re.MULTILINE
)
LEGACY_SEVERITY_HEADER_PATTERN = re.compile(r"^_[^_\n]+_ \| _[^_\n]+_\s*$", re.MULTILINE)
HORIZONTAL_RULE_PATTERN = re.compile(r"^\s*[-*_]{3,}\s*$", re.MULTILINE)
SIGNATURE_PATTERN = re.compile(
    r"^\s*[_*]?(?:(?:Generated|Reviewed|Posted|Powered) by|Source:|Last reviewed commit:)[^\n]*$",
    re.MULTILINE | re.IGNORECASE,
)
BLANK_LINES_PATTERN = re.compile(r"\n{3,}")
