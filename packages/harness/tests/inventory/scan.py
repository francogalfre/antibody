from collections.abc import Callable
from pathlib import Path

import pytest

from antibody.contracts.harness.enums import HarnessFileKind
from antibody.harness.inventory.classify import find_harness_file_kind
from antibody.harness.inventory.limits import MAXIMUM_HARNESS_FILE_SIZE_IN_BYTES
from antibody.harness.inventory.scan import scan_harness_files

WriteRepository = Callable[[dict[str, str]], Path]

EXPECTED_KINDS = {
    "AGENTS.md": HarnessFileKind.AGENTS_INSTRUCTIONS,
    "apps/web/CLAUDE.md": HarnessFileKind.CLAUDE_INSTRUCTIONS,
    "GEMINI.md": HarnessFileKind.GEMINI_INSTRUCTIONS,
    "CONVENTIONS.md": HarnessFileKind.CONVENTIONS_INSTRUCTIONS,
    ".pi/prompts/a.md": HarnessFileKind.PI_INSTRUCTIONS,
    ".cursorrules": HarnessFileKind.CURSOR_RULE,
    ".cursor/rules/style.mdc": HarnessFileKind.CURSOR_RULE,
    ".windsurfrules": HarnessFileKind.WINDSURF_RULE,
    ".claude/rules/python.md": HarnessFileKind.CLAUDE_RULE,
    ".agents/rules/security.md": HarnessFileKind.CLAUDE_RULE,
    ".claude/skills/a/SKILL.md": HarnessFileKind.SKILL,
    ".agents/skills/b/SKILL.md": HarnessFileKind.SKILL,
    ".claude/commands/review.md": HarnessFileKind.COMMAND,
    ".claude/agents/reviewer.md": HarnessFileKind.SUBAGENT,
    ".github/copilot-instructions.md": HarnessFileKind.COPILOT_INSTRUCTIONS,
    ".github/instructions/py.instructions.md": HarnessFileKind.COPILOT_INSTRUCTIONS,
    "eslint.config.js": HarnessFileKind.LINT_CONFIGURATION,
    "biome.json": HarnessFileKind.LINT_CONFIGURATION,
    ".oxlintrc.json": HarnessFileKind.LINT_CONFIGURATION,
    "ruff.toml": HarnessFileKind.LINT_CONFIGURATION,
    "rules/no-default.yml": HarnessFileKind.LINT_CONFIGURATION,
    ".ast-grep/rules/a.yml": HarnessFileKind.LINT_CONFIGURATION,
    "sgconfig.yml": HarnessFileKind.LINT_CONFIGURATION,
    ".semgrep.yml": HarnessFileKind.LINT_CONFIGURATION,
    ".prettierrc": HarnessFileKind.FORMAT_CONFIGURATION,
    "tsconfig.json": HarnessFileKind.TYPE_CONFIGURATION,
    ".dependency-cruiser.js": HarnessFileKind.BOUNDARY_CONFIGURATION,
    ".importlinter": HarnessFileKind.BOUNDARY_CONFIGURATION,
    "scripts/check.sh": HarnessFileKind.CHECK_SCRIPT,
    "lefthook.yml": HarnessFileKind.GIT_HOOK,
    ".husky/pre-commit": HarnessFileKind.GIT_HOOK,
    ".claude/hooks/guard.json": HarnessFileKind.AGENT_HOOK,
    ".cursor/hooks.json": HarnessFileKind.AGENT_HOOK,
    ".github/workflows/ci.yml": HarnessFileKind.CI_WORKFLOW,
    ".claude/settings.json": HarnessFileKind.AGENT_PERMISSIONS,
    ".codex/config.toml": HarnessFileKind.AGENT_PERMISSIONS,
    ".cursorignore": HarnessFileKind.AGENT_PERMISSIONS,
    ".mcp.json": HarnessFileKind.MCP_CONFIGURATION,
    ".cursor/mcp.json": HarnessFileKind.MCP_CONFIGURATION,
    ".codex/setup.sh": HarnessFileKind.ENVIRONMENT_SETUP,
    ".github/copilot-setup-steps.yml": HarnessFileKind.ENVIRONMENT_SETUP,
    ".cursor/environment.json": HarnessFileKind.ENVIRONMENT_SETUP,
    ".env.example": HarnessFileKind.ENVIRONMENT_SETUP,
    ".coderabbit.yaml": HarnessFileKind.REVIEWER_CONFIGURATION,
    "greptile.json": HarnessFileKind.REVIEWER_CONFIGURATION,
    ".cursor/BUGBOT.md": HarnessFileKind.REVIEWER_CONFIGURATION,
    ".github/pull_request_template.md": HarnessFileKind.PULL_REQUEST_TEMPLATE,
    ".github/PULL_REQUEST_TEMPLATE/bug.md": HarnessFileKind.PULL_REQUEST_TEMPLATE,
    ".antibody/memory.md": HarnessFileKind.MEMORY,
}


def test_each_harness_file_gets_its_kind(write_repository: WriteRepository) -> None:
    root = write_repository({path: f"content of {path}" for path in EXPECTED_KINDS})

    files = scan_harness_files(root)

    assert {file.path: file.kind for file in files} == EXPECTED_KINDS
    assert all(file.content == f"content of {file.path}" for file in files)


def test_every_harness_file_kind_is_covered() -> None:
    assert set(EXPECTED_KINDS.values()) == set(HarnessFileKind)


def test_files_are_sorted_and_non_harness_files_are_ignored(
    write_repository: WriteRepository,
) -> None:
    root = write_repository(
        {"src/main.py": "x", "README.md": "x", "b/AGENTS.md": "x", "a/AGENTS.md": "x"}
    )

    assert [file.path for file in scan_harness_files(root)] == ["a/AGENTS.md", "b/AGENTS.md"]


def test_dependency_and_git_directories_are_not_scanned(
    write_repository: WriteRepository,
) -> None:
    root = write_repository(
        {"node_modules/pkg/AGENTS.md": "x", ".git/AGENTS.md": "x", "vendor/CLAUDE.md": "x"}
    )

    assert scan_harness_files(root) == ()


def test_symlinked_files_are_never_read(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret.md").write_text("top secret")
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    (checkout / "AGENTS.md").symlink_to(outside / "secret.md")

    assert scan_harness_files(checkout) == ()


def test_symlinked_directories_are_never_followed(tmp_path: Path) -> None:
    outside = tmp_path / "outside" / "rules"
    outside.mkdir(parents=True)
    (outside / "leak.md").write_text("leak")
    checkout = tmp_path / "checkout"
    (checkout / ".claude").mkdir(parents=True)
    (checkout / ".claude" / "rules").symlink_to(outside, target_is_directory=True)

    assert scan_harness_files(checkout) == ()


def test_oversized_files_are_skipped(write_repository: WriteRepository) -> None:
    root = write_repository({"AGENTS.md": "x" * (MAXIMUM_HARNESS_FILE_SIZE_IN_BYTES + 1)})

    assert scan_harness_files(root) == ()


@pytest.mark.parametrize(
    "path",
    [
        ".agents/skills/x/run.sh",
        ".claude/skills/x/Makefile",
        "docs/guide.md",
        "agents.md",
        ".husky/_/husky",
        "package.json",
        "pyproject.toml",
        "src/index.ts",
    ],
)
def test_unrelated_paths_have_no_kind(path: str) -> None:
    assert find_harness_file_kind(path) is None
