import re

CATEGORY_PREFIX_PATTERN = re.compile(
    r"^\*\*(?:logic|style|syntax|performance|security|correctness)(?::\*\*|\*\*:?)\s*",
    re.IGNORECASE,
)
CATEGORY_CAPTURE_PATTERN = re.compile(
    r"^\*\*(logic|style|syntax|performance|security|correctness)(?::\*\*|\*\*:?)",
    re.IGNORECASE,
)
LEARNING_NOTE_PATTERN = re.compile(r"^\s*Note: If this suggestion[^\n]*$", re.MULTILINE)
FIX_LINK_PATTERN = re.compile(r"\[Fix in [^\]]*\]\([^)]*\)", re.IGNORECASE)
