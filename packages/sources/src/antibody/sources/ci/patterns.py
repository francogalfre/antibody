import re

RULE_IDENTIFIER_PATTERN = re.compile(
    r"(?<![\w-])(?:clippy::[a-z_]+|[A-Z]{1,4}\d{3,4}|(?:@[\w-]+/)?no-[a-z-]+)(?![\w-])"
)
TYPE_ERROR_PATTERN = re.compile(r"(?<![\w-])TS\d{4}(?![\w-])")
