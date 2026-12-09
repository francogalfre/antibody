import re

from antibody.contracts.tool.enums import ToolCategory, ToolName

CHECK_SCRIPT_PATTERN = re.compile(r"scripts/(?:check|verify)(?:-[A-Za-z0-9]+)?\.([a-z]+)")

SHELL_EXTENSION = "sh"

CHECKING_CATEGORIES = frozenset(
    {
        ToolCategory.LINTER,
        ToolCategory.FORMATTER,
        ToolCategory.TYPE_CHECKER,
        ToolCategory.TEST_RUNNER,
        ToolCategory.BOUNDARY_CHECKER,
        ToolCategory.STRUCTURAL_SEARCH,
        ToolCategory.SECURITY_SCANNER,
    }
)

EXECUTABLES_BY_TOOL: dict[ToolName, tuple[str, ...]] = {
    ToolName.TYPESCRIPT: ("tsc",),
    ToolName.AST_GREP: ("sg", "ast-grep"),
    ToolName.CLIPPY: ("cargo",),
    ToolName.RUSTFMT: ("cargo", "rustfmt"),
    ToolName.CARGO_DENY: ("cargo",),
    ToolName.GO_VET: ("go",),
    ToolName.STATICCHECK: ("staticcheck",),
    ToolName.DOTNET_ANALYZERS: ("dotnet",),
}

SCAFFOLDING_COMMANDS = frozenset(
    {"set", "echo", "printf", "exit", "cd", "true", "false", "then", "else", "fi", "do", "done"}
)

NODE_RUNNERS = frozenset({"npm", "pnpm", "yarn", "bun"})
NODE_EXECUTORS = frozenset({"npx", "bunx"})
NODE_EXECUTE_WORDS = frozenset({"exec", "x"})
TARGET_RUNNERS = frozenset({"make", "just"})
PYTHON_RUNNERS = frozenset({"uv", "poetry", "pipenv"})
PYTHON_INTERPRETERS = frozenset({"python", "python3"})

CHECKING_SCRIPT_NAME_PATTERN = re.compile(
    r"lint|type|test|check|verify|validate|format|fmt|tsc|vet"
)
SEGMENT_SEPARATOR_PATTERN = re.compile(r"&&|\|\||[;|]")
ASSIGNMENT_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
MAKE_TARGET_PATTERN = re.compile(r"^([A-Za-z0-9_.-]+)\s*:(?!=)", re.MULTILINE)
JUST_RECIPE_PATTERN = re.compile(r"^@?([A-Za-z0-9_-]+)(?:\s[^:=\n]*)?:(?!=)", re.MULTILINE)

MAKEFILE_PATHS = ("Makefile", "makefile", "GNUmakefile")
JUSTFILE_PATHS = ("justfile", "Justfile", ".justfile")
PACKAGE_MANIFEST_PATH = "package.json"
