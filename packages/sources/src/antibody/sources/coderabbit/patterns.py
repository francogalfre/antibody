import re

ALSO_APPLIES_PATTERN = re.compile(r"^\s*Also applies to:[^\n]*$", re.MULTILINE | re.IGNORECASE)
