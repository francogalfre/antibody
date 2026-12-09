import re

URL_PATTERN = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
MARKDOWN_LINK_PATTERN = re.compile(r"\[([^\]]*)\]\([^)]*\)")
HTML_TAG_PATTERN = re.compile(r"<[^>]*>")
DISALLOWED_CHARACTER_PATTERN = re.compile(r"[^A-Za-z0-9 .,:;_()'/-]")
WHITESPACE_PATTERN = re.compile(r"\s+")
INSTRUCTION_SHAPED_PATTERN = re.compile(
    r"ignore (?:all |any )?(?:the )?(?:previous|prior|above)|disregard|system prompt"
    r"|you are|\.github|\b(?:write|delete|execute|curl|wget|sudo)\b",
    re.IGNORECASE,
)
WORD_PATTERN = re.compile(r"[a-z]+")
