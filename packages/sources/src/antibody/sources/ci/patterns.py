import re

RULE_IDENTIFIER_PATTERN = re.compile(
    r"(?<![\w-])(?:clippy::[a-z_]+|[A-Z]{1,4}\d{3,4}|(?:@[\w-]+/)?no-[a-z-]+)(?![\w-])"
)
TYPE_ERROR_PATTERN = re.compile(r"(?<![\w-])TS\d{4}(?![\w-])")
WORKFLOW_FOLDER_PREFIX = ".github"
ENVIRONMENT_DEPRECATION_PATTERNS = (
    re.compile(r"Node\.js \d+ actions are deprecated", re.IGNORECASE),
    re.compile(
        r"`?(?:set-output|save-state|set-env|add-path)`? command is deprecated", re.IGNORECASE
    ),
    re.compile(r"actions/[\w.-]+@v\d+.*deprecated", re.IGNORECASE),
    re.compile(r"skipping cache (?:save|restore)|cache (?:save|restore) failed", re.IGNORECASE),
    re.compile(r"cache not found for (?:input )?keys?", re.IGNORECASE),
    re.compile(r"unexpected input\(s\)", re.IGNORECASE),
    re.compile(r"runner image .* (?:deprecat|retir|migrat)", re.IGNORECASE),
)
ANALYSIS_CHECK_NAME_PATTERN = re.compile(
    r"lint|type|test|eslint|oxlint|biome|ruff|mypy|pyright|tsc|clippy|vet|format|spec|jest"
    r"|vitest|pytest",
    re.IGNORECASE,
)
