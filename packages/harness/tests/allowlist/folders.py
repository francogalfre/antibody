from pathlib import Path

import pytest

from antibody.harness.allowlist.check import check_path, check_path_in_checkout
from antibody.harness.allowlist.enums import PathDenialReason

NEW_FOLDERS = [
    ".windsurf/rules",
    ".clinerules",
    ".kiro/steering",
    ".github/prompts",
    ".github/chatmodes",
    ".github/agents",
    ".github/instructions",
    ".qodo",
    ".gemini",
    ".semgrep",
    ".ast-grep/rules",
]

ESCAPES = [
    ("{folder}/../../.env", PathDenialReason.PARENT_SEGMENT),
    ("{folder}/../../.github/workflows/ci.yml", PathDenialReason.PARENT_SEGMENT),
    ("{folder}/./a.md", PathDenialReason.CURRENT_SEGMENT),
    ("{folder}//a.md", PathDenialReason.EMPTY_SEGMENT),
    ("/{folder}/a.md", PathDenialReason.ABSOLUTE_PATH),
    ("~/{folder}/a.md", PathDenialReason.HOME_DIRECTORY),
    ("C:/{folder}/a.md", PathDenialReason.DRIVE_PREFIX),
    ("{folder}/a.md\x00.sh", PathDenialReason.CONTROL_CHARACTER),
    ("{folder}/a.md::$DATA", PathDenialReason.ALTERNATE_DATA_STREAM),
]


@pytest.mark.parametrize("folder", NEW_FOLDERS)
@pytest.mark.parametrize(("template", "reason"), ESCAPES)
def test_escapes_through_new_folders_are_rejected(
    folder: str, template: str, reason: PathDenialReason
) -> None:
    assert check_path(template.format(folder=folder)).reason == reason


@pytest.mark.parametrize("folder", NEW_FOLDERS)
def test_backslash_paths_through_new_folders_are_rejected(folder: str) -> None:
    path = folder.replace("/", "\\") + "\\a.md"

    assert check_path(path).reason == PathDenialReason.BACKSLASH


@pytest.mark.parametrize("folder", [".windsurf/rules", ".kiro/steering", ".github/prompts"])
def test_a_symlinked_new_folder_is_rejected(tmp_path: Path, folder: str) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    checkout = tmp_path / "checkout"
    parent = (checkout / folder).parent
    parent.mkdir(parents=True)
    (checkout / folder).symlink_to(outside, target_is_directory=True)

    verdict = check_path_in_checkout(f"{folder}/new.md", checkout)

    assert verdict.reason == PathDenialReason.SYMLINK


def test_a_symlinked_clinerules_file_is_rejected(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("TOKEN=1")
    (tmp_path / ".clinerules").symlink_to(tmp_path / ".env")

    assert check_path_in_checkout(".clinerules", tmp_path).reason == PathDenialReason.SYMLINK


def test_a_symlinked_settings_file_is_rejected(tmp_path: Path) -> None:
    (tmp_path / ".claude").mkdir()
    (tmp_path / "real.json").write_text("{}")
    (tmp_path / ".claude" / "settings.json").symlink_to(tmp_path / "real.json")

    verdict = check_path_in_checkout(".claude/settings.json", tmp_path)

    assert verdict.reason == PathDenialReason.SYMLINK


def test_a_regular_new_surface_passes_the_checkout_check(tmp_path: Path) -> None:
    (tmp_path / ".windsurf" / "rules").mkdir(parents=True)

    assert check_path_in_checkout(".windsurf/rules/new.md", tmp_path).is_writable
