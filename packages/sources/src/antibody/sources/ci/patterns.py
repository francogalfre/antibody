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
GENERIC_EXIT_CODE_PATTERN = re.compile(r"^\s*Process completed with exit code \d+\.?\s*$", re.I)
ERROR_LINE_PATTERN = re.compile(
    r"\b(?:error|errors|failed|failure|fatal|exception|traceback|assertion\w*|cannot|"
    r"undefined|not found|unexpected)\b",
    re.IGNORECASE,
)
FAILED_STEP_CONCLUSION = "FAILURE"
POST_STEP_PREFIXES = ("Post ", "Complete job")
ANSI_ESCAPE_PATTERN = re.compile(r"\x1b\[[0-9;]*m")
TIMESTAMP_PREFIX_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T[\d:.]+Z\s*")
ANALYSIS_CHECK_NAME_PATTERN = re.compile(
    r"lint|type|test|eslint|oxlint|biome|ruff|mypy|pyright|tsc|clippy|vet|format|spec|jest"
    r"|vitest|pytest",
    re.IGNORECASE,
)
