from pathlib import Path

from antibody.contracts.harness.enums import HarnessFileKind
from antibody.harness.inventory.classify import find_harness_file_kind
from antibody.harness.inventory.limits import MAXIMUM_HARNESS_FILE_SIZE_IN_BYTES
from antibody.harness.inventory.scan import scan_harness_files


def write_file(root: Path, relative_path: str, text: str) -> None:
    path = root / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def test_each_harness_file_gets_its_kind(tmp_path: Path) -> None:
    expected = {
        "AGENTS.md": HarnessFileKind.AGENTS_INSTRUCTIONS,
        "apps/web/CLAUDE.md": HarnessFileKind.CLAUDE_INSTRUCTIONS,
        ".claude/rules/python.md": HarnessFileKind.CLAUDE_RULE,
        ".claude/skills/a/SKILL.md": HarnessFileKind.SKILL,
        ".agents/skills/b/SKILL.md": HarnessFileKind.SKILL,
        ".cursor/rules/style.mdc": HarnessFileKind.CURSOR_RULE,
        ".github/copilot-instructions.md": HarnessFileKind.COPILOT_INSTRUCTIONS,
        "GEMINI.md": HarnessFileKind.GEMINI_INSTRUCTIONS,
        "CONVENTIONS.md": HarnessFileKind.CONVENTIONS_INSTRUCTIONS,
        ".cursorrules": HarnessFileKind.CURSOR_RULE,
        ".windsurfrules": HarnessFileKind.WINDSURF_RULE,
        ".coderabbit.yaml": HarnessFileKind.REVIEWER_CONFIGURATION,
        "greptile.json": HarnessFileKind.REVIEWER_CONFIGURATION,
        ".antibody/memory.md": HarnessFileKind.MEMORY,
    }

    for relative_path in expected:
        write_file(tmp_path, relative_path, f"content of {relative_path}")

    files = scan_harness_files(tmp_path)
    assert {file.path: file.kind for file in files} == expected
    assert all(file.content == f"content of {file.path}" for file in files)


def test_files_are_sorted_and_non_harness_files_are_ignored(tmp_path: Path) -> None:
    write_file(tmp_path, "src/main.py", "x")
    write_file(tmp_path, "README.md", "x")
    write_file(tmp_path, "b/AGENTS.md", "x")
    write_file(tmp_path, "a/AGENTS.md", "x")
    assert [file.path for file in scan_harness_files(tmp_path)] == ["a/AGENTS.md", "b/AGENTS.md"]


def test_dependency_and_git_directories_are_not_scanned(tmp_path: Path) -> None:
    write_file(tmp_path, "node_modules/pkg/AGENTS.md", "x")
    write_file(tmp_path, ".git/AGENTS.md", "x")
    assert scan_harness_files(tmp_path) == ()


def test_symlinked_files_are_never_read(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    write_file(outside, "secret.md", "top secret")
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    (checkout / "AGENTS.md").symlink_to(outside / "secret.md")
    assert scan_harness_files(checkout) == ()


def test_symlinked_directories_are_never_followed(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    write_file(outside, "rules/leak.md", "leak")
    checkout = tmp_path / "checkout"
    (checkout / ".claude").mkdir(parents=True)
    (checkout / ".claude" / "rules").symlink_to(outside / "rules", target_is_directory=True)
    assert scan_harness_files(checkout) == ()


def test_oversized_files_are_skipped(tmp_path: Path) -> None:
    write_file(tmp_path, "AGENTS.md", "x" * (MAXIMUM_HARNESS_FILE_SIZE_IN_BYTES + 1))
    assert scan_harness_files(tmp_path) == ()


def test_unrelated_paths_have_no_kind() -> None:
    assert find_harness_file_kind(".agents/skills/x/run.sh") is None
    assert find_harness_file_kind(".claude/skills/x/Makefile") is None
    assert find_harness_file_kind("docs/guide.md") is None
    assert find_harness_file_kind("agents.md") is None
