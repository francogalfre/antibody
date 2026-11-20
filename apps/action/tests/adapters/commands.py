from pathlib import Path

from antibody.action.adapters.commands import detect_check_commands
from antibody.ai.engineer.enums import CheckKind


def test_scripts_become_commands_through_the_lockfile_runner(tmp_path: Path) -> None:
    (tmp_path / "bun.lock").write_text("")
    (tmp_path / "package.json").write_text(
        '{"scripts": {"lint": "x", "check:types": "y", "test": "z"}}'
    )

    assert detect_check_commands(tmp_path) == {
        CheckKind.LINT: "bun run lint",
        CheckKind.TYPES: "bun run check:types",
        CheckKind.TESTS: "bun run test",
    }


def test_no_lockfile_gives_no_commands(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text('{"scripts": {"lint": "x"}}')

    assert detect_check_commands(tmp_path) == {}
