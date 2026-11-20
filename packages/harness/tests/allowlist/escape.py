from pathlib import Path

import pytest

from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.check import check_path, check_path_in_checkout
from antibody.harness.allowlist.enums import PathDenialReason
from antibody.harness.allowlist.escape import find_escape_reason

ESCAPE_CASES = [
    ("", PathDenialReason.EMPTY_PATH),
    ("AGENTS.md\x00.txt", PathDenialReason.CONTROL_CHARACTER),
    ("AGENTS.md\n", PathDenialReason.CONTROL_CHARACTER),
    ("\uff21\uff27\uff25\uff2e\uff34\uff33.md", PathDenialReason.NON_NORMALIZED_UNICODE),
    ("\ufb01le/AGENTS.md", PathDenialReason.NON_NORMALIZED_UNICODE),
    (".claude\\rules\\a.md", PathDenialReason.BACKSLASH),
    ("..\\AGENTS.md", PathDenialReason.BACKSLASH),
    ("/etc/passwd", PathDenialReason.ABSOLUTE_PATH),
    ("/AGENTS.md", PathDenialReason.ABSOLUTE_PATH),
    ("//server/share/AGENTS.md", PathDenialReason.ABSOLUTE_PATH),
    ("~/AGENTS.md", PathDenialReason.HOME_DIRECTORY),
    ("~root/AGENTS.md", PathDenialReason.HOME_DIRECTORY),
    ("C:/Windows/AGENTS.md", PathDenialReason.DRIVE_PREFIX),
    ("c:AGENTS.md", PathDenialReason.DRIVE_PREFIX),
    ("..", PathDenialReason.PARENT_SEGMENT),
    ("../AGENTS.md", PathDenialReason.PARENT_SEGMENT),
    ("docs/../AGENTS.md", PathDenialReason.PARENT_SEGMENT),
    (".claude/rules/../../.env", PathDenialReason.PARENT_SEGMENT),
    ("a/b/../../../AGENTS.md", PathDenialReason.PARENT_SEGMENT),
    (".claude/rules/..", PathDenialReason.PARENT_SEGMENT),
    ("./AGENTS.md", PathDenialReason.CURRENT_SEGMENT),
    ("docs/./AGENTS.md", PathDenialReason.CURRENT_SEGMENT),
    ("docs//AGENTS.md", PathDenialReason.EMPTY_SEGMENT),
    (".claude//rules/a.md", PathDenialReason.EMPTY_SEGMENT),
    (".claude/rules/", PathDenialReason.EMPTY_SEGMENT),
    ("AGENTS.md/", PathDenialReason.EMPTY_SEGMENT),
    ("AGENTS.md.", PathDenialReason.TRAILING_DOT_OR_SPACE),
    ("AGENTS.md ", PathDenialReason.TRAILING_DOT_OR_SPACE),
    (".claude./rules/a.md", PathDenialReason.TRAILING_DOT_OR_SPACE),
    ("docs /AGENTS.md", PathDenialReason.TRAILING_DOT_OR_SPACE),
    ("...", PathDenialReason.TRAILING_DOT_OR_SPACE),
    ("AGENTS\u202e.md", PathDenialReason.DISALLOWED_CHARACTER),
    ("AGENTS\u200b.md", PathDenialReason.DISALLOWED_CHARACTER),
    ("AGENTS\u2066.md", PathDenialReason.DISALLOWED_CHARACTER),
    ("\u0410GENTS.md", PathDenialReason.DISALLOWED_CHARACTER),
    ("docs/$(id).md", PathDenialReason.DISALLOWED_CHARACTER),
    ("docs/a;b.md", PathDenialReason.DISALLOWED_CHARACTER),
    ("docs/a b.md", PathDenialReason.DISALLOWED_CHARACTER),
    ("docs/`a`.md", PathDenialReason.DISALLOWED_CHARACTER),
    ("docs/a|b.md", PathDenialReason.DISALLOWED_CHARACTER),
]


@pytest.mark.parametrize(("path", "reason"), ESCAPE_CASES)
def test_path_trick_is_rejected_with_its_reason(path: str, reason: PathDenialReason) -> None:
    assert find_escape_reason(path) == reason
    verdict = check_path(path)
    assert not verdict.is_writable
    assert verdict.reason == reason


@pytest.mark.parametrize("path", ["AGENTS.md", "docs/AGENTS.md", ".claude/rules/a.md"])
def test_clean_paths_have_no_escape_reason(path: str) -> None:
    assert find_escape_reason(path) is None


def test_symlink_to_a_file_outside_the_repository_is_rejected(tmp_path: Path) -> None:
    outside = tmp_path / "outside.md"
    outside.write_text("secret")
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    (checkout / "AGENTS.md").symlink_to(outside)
    verdict = check_path_in_checkout("AGENTS.md", checkout)
    assert verdict.reason == PathDenialReason.SYMLINK


def test_symlink_inside_the_allowlist_pointing_at_a_forbidden_file_is_rejected(
    tmp_path: Path,
) -> None:
    (tmp_path / ".env").write_text("TOKEN=1")
    (tmp_path / "CLAUDE.md").symlink_to(tmp_path / ".env")
    assert check_path_in_checkout("CLAUDE.md", tmp_path).reason == PathDenialReason.SYMLINK


def test_symlinked_parent_directory_is_rejected(tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    checkout = tmp_path / "checkout"
    (checkout / ".claude").mkdir(parents=True)
    (checkout / ".claude" / "rules").symlink_to(outside, target_is_directory=True)
    verdict = check_path_in_checkout(".claude/rules/new.md", checkout)
    assert verdict.reason == PathDenialReason.SYMLINK


def test_symlink_to_a_file_inside_the_repository_is_still_rejected(tmp_path: Path) -> None:
    (tmp_path / "real.md").write_text("x")
    (tmp_path / "AGENTS.md").symlink_to(tmp_path / "real.md")
    assert check_path_in_checkout("AGENTS.md", tmp_path).reason == PathDenialReason.SYMLINK


def test_regular_file_and_missing_file_in_checkout_are_allowed(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("x")
    assert check_path_in_checkout("AGENTS.md", tmp_path).is_writable
    assert check_path_in_checkout(".claude/rules/new.md", tmp_path).is_writable


def test_path_that_fails_the_pure_check_is_not_checked_on_disk(tmp_path: Path) -> None:
    verdict = check_path_in_checkout("../AGENTS.md", tmp_path)
    assert verdict.reason == PathDenialReason.PARENT_SEGMENT


def test_tier_is_kept_for_a_regular_file_in_the_checkout(tmp_path: Path) -> None:
    (tmp_path / "lefthook.yml").write_text("x")
    (tmp_path / ".mcp.json").write_text("{}")

    assert check_path_in_checkout("lefthook.yml", tmp_path).tier == RiskTier.SENSITIVE
    assert check_path_in_checkout(".mcp.json", tmp_path).tier == RiskTier.REPORT_ONLY
    assert check_path_in_checkout("package.json", tmp_path).tier == RiskTier.NEVER


def test_created_workflow_in_checkout_is_sensitive_unless_it_is_a_symlink(tmp_path: Path) -> None:
    path = ".github/workflows/review.yml"
    (tmp_path / ".github" / "workflows").mkdir(parents=True)

    assert check_path_in_checkout(path, tmp_path, frozenset({path})).tier == RiskTier.SENSITIVE

    (tmp_path / "real.yml").write_text("x")
    (tmp_path / path).symlink_to(tmp_path / "real.yml")

    verdict = check_path_in_checkout(path, tmp_path, frozenset({path}))

    assert verdict.reason == PathDenialReason.SYMLINK
