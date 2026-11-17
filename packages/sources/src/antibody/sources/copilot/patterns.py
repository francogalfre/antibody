import re

SUGGESTION_BLOCK_PATTERN = re.compile(r"```suggestion\b.*?```", re.DOTALL)
