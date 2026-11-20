from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import locations

TOOL_CATEGORIES: dict[ToolName, ToolCategory] = {
    ToolName.CODERABBIT: ToolCategory.REVIEWER,
    ToolName.GREPTILE: ToolCategory.REVIEWER,
    ToolName.COPILOT: ToolCategory.REVIEWER,
    ToolName.CURSOR_BUGBOT: ToolCategory.REVIEWER,
    ToolName.ESLINT: ToolCategory.LINTER,
    ToolName.BIOME: ToolCategory.LINTER,
    ToolName.OXLINT: ToolCategory.LINTER,
    ToolName.RUFF: ToolCategory.LINTER,
    ToolName.PRETTIER: ToolCategory.FORMATTER,
    ToolName.TYPESCRIPT: ToolCategory.TYPE_CHECKER,
    ToolName.PYRIGHT: ToolCategory.TYPE_CHECKER,
    ToolName.MYPY: ToolCategory.TYPE_CHECKER,
    ToolName.PYTEST: ToolCategory.TEST_RUNNER,
    ToolName.VITEST: ToolCategory.TEST_RUNNER,
    ToolName.JEST: ToolCategory.TEST_RUNNER,
    ToolName.LEFTHOOK: ToolCategory.GIT_HOOKS,
    ToolName.HUSKY: ToolCategory.GIT_HOOKS,
    ToolName.GITHUB_ACTIONS: ToolCategory.CONTINUOUS_INTEGRATION,
    ToolName.CLAUDE_CODE: ToolCategory.CODING_AGENT,
    ToolName.CODEX: ToolCategory.CODING_AGENT,
    ToolName.CURSOR: ToolCategory.CODING_AGENT,
    ToolName.PI: ToolCategory.CODING_AGENT,
}

MARKER_PATTERNS: tuple[tuple[ToolName, str], ...] = (
    (ToolName.CODERABBIT, locations.CODERABBIT_FILE),
    (ToolName.GREPTILE, locations.GREPTILE_FILE),
    (ToolName.GREPTILE, locations.GREPTILE_TREE),
    (ToolName.COPILOT, locations.COPILOT_INSTRUCTIONS_FILE),
    (ToolName.COPILOT, locations.COPILOT_INSTRUCTIONS_TREE),
    (ToolName.COPILOT, locations.COPILOT_SETUP_FILE),
    (ToolName.COPILOT, r"\.github/workflows/copilot-setup-steps\.ya?ml"),
    (ToolName.CURSOR_BUGBOT, locations.BUGBOT_FILE),
    (ToolName.ESLINT, locations.ESLINT_FILE),
    (ToolName.BIOME, locations.BIOME_FILE),
    (ToolName.OXLINT, locations.OXLINT_FILE),
    (ToolName.RUFF, locations.RUFF_FILE),
    (ToolName.PRETTIER, locations.PRETTIER_FILE),
    (ToolName.TYPESCRIPT, locations.TYPESCRIPT_FILE),
    (ToolName.PYRIGHT, locations.ANYWHERE + r"pyrightconfig\.json"),
    (ToolName.MYPY, locations.ANYWHERE + r"\.?mypy\.ini"),
    (ToolName.PYTEST, locations.ANYWHERE + r"pytest\.ini"),
    (ToolName.VITEST, locations.ANYWHERE + r"vitest\.config\.[cm]?[jt]s"),
    (ToolName.JEST, locations.ANYWHERE + r"jest\.config\.[cm]?[jt]s"),
    (ToolName.LEFTHOOK, locations.LEFTHOOK_FILE),
    (ToolName.HUSKY, locations.HUSKY_TREE),
    (ToolName.GITHUB_ACTIONS, locations.WORKFLOW_FILE),
    (ToolName.CLAUDE_CODE, locations.CLAUDE_FILE),
    (ToolName.CLAUDE_CODE, r"\.claude/.+"),
    (ToolName.CODEX, locations.AGENTS_FILE),
    (ToolName.CODEX, r"\.codex/.+"),
    (ToolName.CURSOR, r"\.cursor/.+"),
    (ToolName.CURSOR, locations.CURSOR_RULES_FILE),
    (ToolName.PI, r"\.pi/.+"),
)

NODE_DEPENDENCY_TOOLS: dict[str, ToolName] = {
    "eslint": ToolName.ESLINT,
    "@biomejs/biome": ToolName.BIOME,
    "oxlint": ToolName.OXLINT,
    "prettier": ToolName.PRETTIER,
    "typescript": ToolName.TYPESCRIPT,
    "vitest": ToolName.VITEST,
    "jest": ToolName.JEST,
    "lefthook": ToolName.LEFTHOOK,
    "husky": ToolName.HUSKY,
}

PYTHON_DEPENDENCY_TOOLS: dict[str, ToolName] = {
    "ruff": ToolName.RUFF,
    "pyright": ToolName.PYRIGHT,
    "mypy": ToolName.MYPY,
    "pytest": ToolName.PYTEST,
}

PACKAGE_MANIFEST_NAME = "package.json"
PYPROJECT_NAME = "pyproject.toml"
