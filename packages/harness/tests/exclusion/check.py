from collections.abc import Callable
from pathlib import Path

import pytest

from antibody.contracts.audit.schema import AuditCheck
from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.tool.enums import ToolName
from antibody.harness.audit import rules
from antibody.harness.audit.build import build_harness_audit
from antibody.harness.audit.schema import AuditInput
from antibody.harness.detect.tools import detect_tools
from antibody.harness.exclusion.check import is_path_excluded
from antibody.harness.inventory.scan import scan_harness_files
from antibody.harness.inventory.walk import list_relative_file_paths

WriteRepository = Callable[[dict[str, str]], Path]

LONG_INSTRUCTIONS = "line\n" * 500


def audit_checks(root: Path) -> dict[str, AuditCheck]:
    audit = build_harness_audit(
        AuditInput(
            repository="owner/name",
            checkout_directory=root,
            harness_files=scan_harness_files(root),
            detected_tools=detect_tools(root),
        )
    )

    return {check.id: check for check in audit.checks}


@pytest.mark.parametrize(
    "path",
    [
        "packages/ai/evals/fixtures/case/GEMINI.md",
        "tests/fixtures/AGENTS.md",
        "src/testdata/package.json",
        "node_modules/pkg/AGENTS.md",
        "vendor/lib/CLAUDE.md",
        "third_party/x/AGENTS.md",
        ".agents/skills/lint/references/AGENTS.md",
        ".claude/skills/lint/references/rules.md",
        "skills/lint/references/guide.md",
        ".agents/skills/lint/AGENTS.md",
        ".agents/skills/lint/package.json",
        ".agents/skills/lint/scripts/run.sh",
    ],
)
def test_foreign_files_are_excluded(path: str) -> None:
    assert is_path_excluded(path)


@pytest.mark.parametrize(
    "path",
    [
        "AGENTS.md",
        "apps/web/CLAUDE.md",
        ".cursor/rules/style.mdc",
        ".github/copilot-instructions.md",
        ".agents/skills/lint/SKILL.md",
        ".claude/skills/lint/rules/extra.md",
        "scripts/check.sh",
    ],
)
def test_real_entry_points_are_kept(path: str) -> None:
    assert not is_path_excluded(path)


def test_walk_skips_excluded_files(write_repository: WriteRepository) -> None:
    root = write_repository(
        {
            "AGENTS.md": "x",
            "evals/fixtures/a/GEMINI.md": "x",
            ".agents/skills/s/SKILL.md": "x",
            ".agents/skills/s/references/doc.md": "x",
        }
    )

    assert set(list_relative_file_paths(root)) == {"AGENTS.md", ".agents/skills/s/SKILL.md"}


def test_skill_references_do_not_count_as_skill_files(write_repository: WriteRepository) -> None:
    root = write_repository({".agents/skills/s/references/doc.md": "x"})

    assert scan_harness_files(root) == ()


def test_fixtures_do_not_change_the_audit(write_repository: WriteRepository) -> None:
    base = {"AGENTS.md": "# Rules\n", "CLAUDE.md": "@AGENTS.md\n", "package.json": "{}"}
    clean_root = write_repository(base)
    clean_checks = audit_checks(clean_root)

    noisy_root = write_repository(
        {
            **base,
            "packages/ai/evals/fixtures/case/GEMINI.md": "# fixture\n",
            "packages/ai/evals/fixtures/case/AGENTS.md": LONG_INSTRUCTIONS,
            ".agents/skills/s/references/AGENTS.md": LONG_INSTRUCTIONS,
            "fixtures/.gemini/settings.json": "{}",
        }
    )
    noisy_checks = audit_checks(noisy_root)

    assert noisy_checks == clean_checks
    assert noisy_checks[rules.INSTRUCTIONS_ARE_SHORT.id].is_passing
    assert all(
        "fixtures" not in path for check in noisy_checks.values() for path in check.evidence_paths
    )


def test_fixture_gemini_file_is_not_detected_as_an_agent(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({"fixtures/GEMINI.md": "x", "fixtures/.gemini/settings.json": "{}"})

    names = {tool.name for tool in detect_tools(root)}

    assert ToolName.GEMINI_CLI not in names


def test_prebuilt_inputs_with_fixture_files_are_filtered(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({"AGENTS.md": "x", "fixtures/a/GEMINI.md": "y"})
    files = tuple(
        file.model_copy(update={"kind": HarnessFileKind.GEMINI_INSTRUCTIONS})
        for file in scan_harness_files(root)
    )
    fixture_file = files[0].model_copy(update={"path": "fixtures/a/GEMINI.md"})
    audit = build_harness_audit(
        AuditInput(
            repository="owner/name",
            checkout_directory=root,
            harness_files=(*files, fixture_file),
            detected_tools=(),
        )
    )

    assert "fixtures/a/GEMINI.md" not in audit.harness_paths


def test_missing_check_command_names_every_entry_point(write_repository: WriteRepository) -> None:
    root = write_repository({"README.md": "x"})

    detail = audit_checks(root)[rules.ONE_CHECK_COMMAND.id].detail

    assert "scripts/check" in detail
    assert "package.json" in detail
    assert "Makefile" in detail
