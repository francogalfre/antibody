from collections.abc import Callable
from pathlib import Path

import pytest

from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.detect.tools import detect_tools

WriteRepository = Callable[[dict[str, str]], Path]

MARKER_CASES = [
    (".coderabbit.yaml", ToolName.CODERABBIT, ToolCategory.REVIEWER),
    ("greptile.json", ToolName.GREPTILE, ToolCategory.REVIEWER),
    (".greptile/rules.md", ToolName.GREPTILE, ToolCategory.REVIEWER),
    (".github/copilot-instructions.md", ToolName.COPILOT, ToolCategory.REVIEWER),
    (".github/instructions/a.instructions.md", ToolName.COPILOT, ToolCategory.REVIEWER),
    (".github/workflows/copilot-setup-steps.yml", ToolName.COPILOT, ToolCategory.REVIEWER),
    (".cursor/BUGBOT.md", ToolName.CURSOR_BUGBOT, ToolCategory.REVIEWER),
    ("eslint.config.mjs", ToolName.ESLINT, ToolCategory.LINTER),
    (".eslintrc.json", ToolName.ESLINT, ToolCategory.LINTER),
    ("biome.jsonc", ToolName.BIOME, ToolCategory.LINTER),
    (".oxlintrc.json", ToolName.OXLINT, ToolCategory.LINTER),
    (".prettierrc", ToolName.PRETTIER, ToolCategory.FORMATTER),
    ("prettier.config.js", ToolName.PRETTIER, ToolCategory.FORMATTER),
    ("ruff.toml", ToolName.RUFF, ToolCategory.LINTER),
    ("apps/web/tsconfig.json", ToolName.TYPESCRIPT, ToolCategory.TYPE_CHECKER),
    ("pyrightconfig.json", ToolName.PYRIGHT, ToolCategory.TYPE_CHECKER),
    ("mypy.ini", ToolName.MYPY, ToolCategory.TYPE_CHECKER),
    ("pytest.ini", ToolName.PYTEST, ToolCategory.TEST_RUNNER),
    ("vitest.config.ts", ToolName.VITEST, ToolCategory.TEST_RUNNER),
    ("jest.config.js", ToolName.JEST, ToolCategory.TEST_RUNNER),
    ("lefthook.yml", ToolName.LEFTHOOK, ToolCategory.GIT_HOOKS),
    (".husky/pre-commit", ToolName.HUSKY, ToolCategory.GIT_HOOKS),
    (".github/workflows/ci.yml", ToolName.GITHUB_ACTIONS, ToolCategory.CONTINUOUS_INTEGRATION),
    ("CLAUDE.md", ToolName.CLAUDE_CODE, ToolCategory.CODING_AGENT),
    (".claude/settings.json", ToolName.CLAUDE_CODE, ToolCategory.CODING_AGENT),
    ("AGENTS.md", ToolName.CODEX, ToolCategory.CODING_AGENT),
    (".codex/config.toml", ToolName.CODEX, ToolCategory.CODING_AGENT),
    (".cursor/rules/a.mdc", ToolName.CURSOR, ToolCategory.CODING_AGENT),
    (".cursorrules", ToolName.CURSOR, ToolCategory.CODING_AGENT),
    (".pi/prompts/a.md", ToolName.PI, ToolCategory.CODING_AGENT),
]


@pytest.mark.parametrize(("path", "name", "category"), MARKER_CASES)
def test_marker_file_detects_its_tool(
    write_repository: WriteRepository, path: str, name: ToolName, category: ToolCategory
) -> None:
    root = write_repository({path: "x"})

    tools = {tool.name: tool for tool in detect_tools(root)}

    assert tools[name].category == category
    assert tools[name].evidence_path == path


def test_a_bare_repository_has_no_tools(bare_repository: Path) -> None:
    assert detect_tools(bare_repository) == ()


def test_node_dependencies_are_detected_from_package_json(
    write_repository: WriteRepository,
) -> None:
    manifest = (
        '{"dependencies": {"husky": "9"},'
        ' "devDependencies": {"eslint": "9", "@biomejs/biome": "2", "jest": "30", "left-pad": "1"}}'
    )
    root = write_repository({"package.json": manifest})

    tools = {tool.name: tool.evidence_path for tool in detect_tools(root)}

    assert tools == {
        ToolName.BIOME: "package.json",
        ToolName.ESLINT: "package.json",
        ToolName.HUSKY: "package.json",
        ToolName.JEST: "package.json",
    }


def test_python_dependencies_are_detected_from_pyproject(
    write_repository: WriteRepository,
) -> None:
    pyproject = (
        '[project]\ndependencies = ["Ruff>=0.1", "requests"]\n\n'
        '[dependency-groups]\ndev = ["pytest==9", {include-group = "other"}, "my_pyright"]\n'
        'other = ["mypy"]\n'
    )
    root = write_repository({"pyproject.toml": pyproject})

    names = {tool.name for tool in detect_tools(root)}

    assert names == {ToolName.RUFF, ToolName.PYTEST, ToolName.MYPY}


def test_pyproject_tool_tables_detect_tools(write_repository: WriteRepository) -> None:
    pyproject = "[tool.ruff]\nline-length = 99\n\n[tool.pytest.ini_options]\n\n[tool.pyright]\n"
    root = write_repository({"pyproject.toml": pyproject})

    names = {tool.name for tool in detect_tools(root)}

    assert names == {ToolName.RUFF, ToolName.PYTEST, ToolName.PYRIGHT}


def test_marker_evidence_wins_over_manifest_evidence(write_repository: WriteRepository) -> None:
    root = write_repository(
        {"package.json": '{"devDependencies": {"eslint": "9"}}', "eslint.config.js": ""}
    )

    tools = {tool.name: tool.evidence_path for tool in detect_tools(root)}

    assert tools[ToolName.ESLINT] == "eslint.config.js"


def test_malformed_manifests_detect_nothing(write_repository: WriteRepository) -> None:
    root = write_repository({"package.json": "{not json", "pyproject.toml": "[[[ nope"})

    assert detect_tools(root) == ()


def test_tools_in_vendored_folders_are_ignored(write_repository: WriteRepository) -> None:
    root = write_repository(
        {
            "node_modules/x/package.json": '{"dependencies": {"eslint": "9"}}',
            "vendor/.coderabbit.yaml": "",
        }
    )

    assert detect_tools(root) == ()


def test_symlinked_manifests_are_never_read(tmp_path: Path) -> None:
    outside = tmp_path / "outside.json"
    outside.write_text('{"dependencies": {"eslint": "9"}}')
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    (checkout / "package.json").symlink_to(outside)

    assert detect_tools(checkout) == ()


def test_the_healthy_repository_is_fully_detected(healthy_repository: Path) -> None:
    names = {tool.name for tool in detect_tools(healthy_repository)}

    assert names >= {
        ToolName.CODERABBIT,
        ToolName.ESLINT,
        ToolName.PRETTIER,
        ToolName.TYPESCRIPT,
        ToolName.VITEST,
        ToolName.PYRIGHT,
        ToolName.LEFTHOOK,
        ToolName.GITHUB_ACTIONS,
        ToolName.CLAUDE_CODE,
        ToolName.CODEX,
    }
