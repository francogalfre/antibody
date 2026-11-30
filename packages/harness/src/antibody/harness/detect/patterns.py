from antibody.contracts.tool.enums import ToolName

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
    "dependency-cruiser": ToolName.DEPENDENCY_CRUISER,
    "eslint-plugin-boundaries": ToolName.ESLINT_PLUGIN_BOUNDARIES,
    "nx": ToolName.NX,
}

PYTHON_DEPENDENCY_TOOLS: dict[str, ToolName] = {
    "ruff": ToolName.RUFF,
    "pyright": ToolName.PYRIGHT,
    "mypy": ToolName.MYPY,
    "pytest": ToolName.PYTEST,
    "black": ToolName.BLACK,
    "isort": ToolName.ISORT,
    "import-linter": ToolName.IMPORT_LINTER,
    "semgrep": ToolName.SEMGREP,
    "pre-commit": ToolName.PRE_COMMIT,
}

PACKAGE_MANIFEST_NAME = "package.json"
PYPROJECT_NAME = "pyproject.toml"
