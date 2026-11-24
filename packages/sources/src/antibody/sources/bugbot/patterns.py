import re

BUGBOT_MARKER_PATTERN = re.compile(r"<!--\s*BUGBOT_BUG_ID:[^>]*-->")
BUGBOT_SEVERITY_PATTERN = re.compile(r"\*\*(High|Medium|Low) Severity\*\*", re.IGNORECASE)
BUGBOT_TITLE_PATTERN = re.compile(r"^#{1,6}\s+(.+)$", re.MULTILINE)
