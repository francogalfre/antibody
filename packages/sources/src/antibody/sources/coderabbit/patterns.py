import re

ALSO_APPLIES_PATTERN = re.compile(r"^\s*Also applies to:[^\n]*$", re.MULTILINE | re.IGNORECASE)
HIDDEN_MARKUP_PATTERN = re.compile(r"<!--.*?-->|<picture>.*?</picture>", re.DOTALL)
SEVERITY_LABEL_PATTERN = re.compile(r"\b(Critical|Major|Minor|Trivial|Nitpick)\b", re.IGNORECASE)
HEADLINE_PATTERN = re.compile(r"^\*\*([^*\n]+)\*\*$")
