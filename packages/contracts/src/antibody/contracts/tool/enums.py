from enum import StrEnum


class ToolCategory(StrEnum):
    REVIEWER = "reviewer"
    LINTER = "linter"
    FORMATTER = "formatter"
    TYPE_CHECKER = "type_checker"
    TEST_RUNNER = "test_runner"
    GIT_HOOKS = "git_hooks"
    CONTINUOUS_INTEGRATION = "continuous_integration"
    CODING_AGENT = "coding_agent"


class ToolName(StrEnum):
    CODERABBIT = "coderabbit"
    GREPTILE = "greptile"
    COPILOT = "copilot"
    CURSOR_BUGBOT = "cursor_bugbot"
    ESLINT = "eslint"
    BIOME = "biome"
    OXLINT = "oxlint"
    PRETTIER = "prettier"
    RUFF = "ruff"
    TYPESCRIPT = "typescript"
    PYRIGHT = "pyright"
    MYPY = "mypy"
    PYTEST = "pytest"
    VITEST = "vitest"
    JEST = "jest"
    LEFTHOOK = "lefthook"
    HUSKY = "husky"
    GITHUB_ACTIONS = "github_actions"
    CLAUDE_CODE = "claude_code"
    CODEX = "codex"
    CURSOR = "cursor"
    PI = "pi"
