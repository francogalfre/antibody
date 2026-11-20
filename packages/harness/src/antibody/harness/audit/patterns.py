import re

CHECK_COMMAND_NAMES = ("check", "verify", "validate")
CHECK_KEYWORD_PATTERN = re.compile(
    r"\b(?:lint|test|tests|check|typecheck|tsc|pytest|ruff|pyright|mypy|vitest|jest"
    r"|eslint|biome|oxlint|prettier)\b"
)
MAKE_CHECK_TARGET_PATTERN = re.compile(r"^(?:check|verify|validate)\s*:", re.MULTILINE)
TASK_RUNNER_FILE_NAMES = ("Makefile", "justfile")
ROOT_PACKAGE_MANIFEST = "package.json"
ROOT_PYPROJECT = "pyproject.toml"
