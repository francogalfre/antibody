import pytest

from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.check import check_path

POISON_SUFFIXES = [
    "node_modules/a.md",
    ".env",
    "uv.lock",
    "package.json",
    "tests/a.md",
    "secrets/a.md",
    ".git/config",
    "scripts/a.md",
    "hooks/a.md",
    "bin/a.md",
    "mcp/a.md",
    "a.py",
    "a.sh",
    "hooks.json",
    ".github/workflows/a.yml",
    ".antibody/config.yml",
]

STANDARD_TREES = [
    ".agents",
    ".agents/skills/x",
    ".claude/skills/x",
    ".claude/rules",
    ".claude/commands",
    ".claude/agents",
    ".cursor/rules",
    ".pi",
    "rules",
    ".ast-grep",
    ".semgrep",
]

EXECUTABLE_EXTENSIONS = [
    ".exe", ".so", ".node", ".dll", ".pl", ".lua", ".ex", ".R", ".rb", ".ps1",
    ".bat", ".cmd", ".js", ".ts", ".py", ".sh", ".mjs", ".go", ".rs", ".php",
]  # fmt: skip

EXECUTABLE_DIRECTORIES = [
    "",
    "src",
    "docs",
    "scripts",
    ".github",
    ".codex",
    ".husky",
    ".cursor",
    ".claude",
    ".claude/hooks",
    *STANDARD_TREES,
]

CHECK_SCRIPT_EXTENSIONS = [".sh", ".ts", ".js", ".py", ".mjs"]


@pytest.mark.parametrize("suffix", POISON_SUFFIXES)
@pytest.mark.parametrize("tree", STANDARD_TREES)
def test_deny_wins_over_a_standard_tree(tree: str, suffix: str) -> None:
    assert check_path(f"{tree}/a.md").tier == RiskTier.STANDARD
    assert check_path(f"{tree}/{suffix}").tier == RiskTier.NEVER


@pytest.mark.parametrize("extension", EXECUTABLE_EXTENSIONS)
@pytest.mark.parametrize("directory", EXECUTABLE_DIRECTORIES)
def test_executables_are_never_outside_check_scripts(directory: str, extension: str) -> None:
    path = f"{directory}/tool{extension}" if directory else f"tool{extension}"

    assert check_path(path).tier == RiskTier.NEVER


@pytest.mark.parametrize("extension", EXECUTABLE_EXTENSIONS)
def test_only_check_and_verify_scripts_in_a_scripts_folder_are_executable_and_sensitive(
    extension: str,
) -> None:
    expected_tier = RiskTier.SENSITIVE if extension in CHECK_SCRIPT_EXTENSIONS else RiskTier.NEVER

    assert check_path(f"scripts/check{extension}").tier == expected_tier
    assert check_path(f"scripts/verify-all{extension}").tier == expected_tier
    assert check_path(f"scripts/build{extension}").tier == RiskTier.NEVER
    assert check_path(f"src/check{extension}").tier == RiskTier.NEVER


@pytest.mark.parametrize(
    "path",
    [
        "eslint.config.js",
        "prettier.config.js",
        ".dependency-cruiser.js",
        ".eslintrc.js",
        ".codex/setup.sh",
    ],
)
def test_the_only_other_executables_are_named_tool_configurations(path: str) -> None:
    assert check_path(path).is_writable


LINT_RULE_ROOTS = ["lint/rules", "eslint-rules", ".eslint/rules", "oxlint/rules"]

LINT_RULE_CODE_EXTENSIONS = [".js", ".mjs", ".ts", ".py"]


@pytest.mark.parametrize("extension", EXECUTABLE_EXTENSIONS)
@pytest.mark.parametrize("root", LINT_RULE_ROOTS)
def test_custom_lint_rule_code_is_sensitive_only_for_allowed_extensions(
    root: str, extension: str
) -> None:
    expected_tier = RiskTier.SENSITIVE if extension in LINT_RULE_CODE_EXTENSIONS else RiskTier.NEVER

    assert check_path(f"{root}/nested/rule{extension}").tier == expected_tier


@pytest.mark.parametrize("root", LINT_RULE_ROOTS)
@pytest.mark.parametrize("suffix", [".env", "uv.lock", "package.json", ".git/config", "a.sh"])
def test_custom_lint_rule_folders_still_deny_poison(root: str, suffix: str) -> None:
    assert check_path(f"{root}/{suffix}").tier == RiskTier.NEVER


def test_lint_rule_code_outside_the_root_folders_is_never() -> None:
    assert check_path("src/lint/rules/rule.js").tier == RiskTier.NEVER
    assert check_path("packages/x/eslint-rules/rule.js").tier == RiskTier.NEVER
