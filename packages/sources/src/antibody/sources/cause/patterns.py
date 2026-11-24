import re

VERIFICATION_CHECK_PATTERN = re.compile(
    r"test|lint|check|typecheck|types|pytest|vitest|jest|ruff|eslint|oxlint|biome|mypy|pyright|tsc",
    re.IGNORECASE,
)
