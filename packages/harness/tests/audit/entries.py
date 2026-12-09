from collections.abc import Callable
from pathlib import Path

import pytest

from antibody.contracts.configuration.enums import SupportedAgent
from antibody.harness.audit import rules
from antibody.harness.audit.build import build_harness_audit
from antibody.harness.audit.schema import AuditInput
from antibody.harness.detect.tools import detect_tools
from antibody.harness.inventory.scan import scan_harness_files

WriteRepository = Callable[[dict[str, str]], Path]


def is_entry_check_passing(root: Path, agent: SupportedAgent) -> bool:
    audit = build_harness_audit(
        AuditInput(
            repository="owner/name",
            checkout_directory=root,
            harness_files=scan_harness_files(root),
            detected_tools=detect_tools(root),
            supported_agents=(agent,),
        )
    )

    return next(c for c in audit.checks if c.id == rules.AGENT_ENTRY_POINTS.id).is_passing


@pytest.mark.parametrize(
    ("agent", "files"),
    [
        (SupportedAgent.CLAUDE_CODE, {"AGENTS.md": "x", "CLAUDE.md": "@AGENTS.md\n"}),
        (SupportedAgent.CLAUDE_CODE, {"AGENTS.md": "x", ".claude/CLAUDE.md": "@../AGENTS.md\n"}),
        (SupportedAgent.CLAUDE_CODE, {"CLAUDE.md": "rules"}),
        (SupportedAgent.CODEX, {"AGENTS.md": "x"}),
        (SupportedAgent.CURSOR, {".cursor/rules/style.mdc": "x"}),
        (SupportedAgent.COPILOT, {".github/copilot-instructions.md": "x"}),
        (SupportedAgent.PI, {"CLAUDE.md": "x"}),
        (SupportedAgent.PI, {"AGENTS.md": "x"}),
    ],
)
def test_an_agent_with_its_entry_points_passes(
    write_repository: WriteRepository, agent: SupportedAgent, files: dict[str, str]
) -> None:
    assert is_entry_check_passing(write_repository(files), agent)


@pytest.mark.parametrize(
    ("agent", "files"),
    [
        (SupportedAgent.CLAUDE_CODE, {"AGENTS.md": "x", "CLAUDE.md": "standalone"}),
        (SupportedAgent.CLAUDE_CODE, {"README.md": "x"}),
        (SupportedAgent.CODEX, {"CLAUDE.md": "x"}),
        (SupportedAgent.CURSOR, {"AGENTS.md": "x"}),
        (SupportedAgent.COPILOT, {"AGENTS.md": "x"}),
        (SupportedAgent.PI, {"README.md": "x"}),
    ],
)
def test_an_agent_missing_an_entry_point_fails(
    write_repository: WriteRepository, agent: SupportedAgent, files: dict[str, str]
) -> None:
    assert not is_entry_check_passing(write_repository(files), agent)


def test_no_declared_agents_means_the_check_passes(write_repository: WriteRepository) -> None:
    root = write_repository({"README.md": "x"})
    audit = build_harness_audit(
        AuditInput(
            repository="owner/name",
            checkout_directory=root,
            harness_files=scan_harness_files(root),
            detected_tools=detect_tools(root),
        )
    )

    assert next(c for c in audit.checks if c.id == rules.AGENT_ENTRY_POINTS.id).is_passing
