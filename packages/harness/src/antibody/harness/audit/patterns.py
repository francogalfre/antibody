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

DOCUMENTED_COMMAND_PATTERN = re.compile(
    r"\bpytest\b|(?:bun|npm|pnpm|yarn|npx|make|just|uv|poetry|pytest|cargo|go|gradle|mvn|dotnet|bundle|rake"
    r"|composer|mix|swift)\s[^\n`]*\b(?:check|verify|validate|test|tests|lint|typecheck)\b"
)
MEMORY_REFERENCE_PATTERN = re.compile(r"\.antibody/memory\.md")
DECISION_LOG_PATH_PATTERN = re.compile(
    r"(?:(?:^|/)(?:adr|adrs|decisions)/[^/]+\.md|(?:^|/)(?:DECISIONS|decisions)\.md)"
)
MONOREPO_CONTAINER_NAMES = frozenset({"apps", "packages", "services", "libs", "modules", "crates"})
MINIMUM_AREAS_FOR_SCOPED_RULES = 3
NESTED_PATH_DEPTH = 2
MONOREPO_AREA_DEPTH = 2
