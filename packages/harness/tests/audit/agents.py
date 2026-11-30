from collections.abc import Callable
from pathlib import Path

import pytest

from antibody.contracts.audit.schema import AuditCheck, HarnessAudit
from antibody.harness.audit import rules
from antibody.harness.audit.build import build_harness_audit
from antibody.harness.audit.schema import AuditInput
from antibody.harness.detect.tools import detect_tools
from antibody.harness.inventory.scan import scan_harness_files

WriteRepository = Callable[[dict[str, str]], Path]


def audit_checkout(checkout_directory: Path) -> HarnessAudit:
    return build_harness_audit(
        AuditInput(
            repository="owner/name",
            checkout_directory=checkout_directory,
            harness_files=scan_harness_files(checkout_directory),
            detected_tools=detect_tools(checkout_directory),
        )
    )


def find_check(audit: HarnessAudit, rule_id: str) -> AuditCheck:
    return next(check for check in audit.checks if check.id == rule_id)


@pytest.mark.parametrize(
    ("files", "instruction"),
    [
        ({".windsurf/rules/a.md": "x"}, "AGENTS.md"),
        ({".clinerules/a.md": "x"}, ".kiro/steering/a.md"),
        ({".gemini/settings.json": "{}"}, "GEMINI.md"),
        ({".kiro/steering/a.md": "x"}, "AGENTS.md"),
        ({".rules": "x"}, "AGENTS.md"),
        ({"CONVENTIONS.md": "x"}, "CONVENTIONS.md"),
    ],
)
def test_instructions_are_checked_for_the_new_coding_agents(
    write_repository: WriteRepository, files: dict[str, str], instruction: str
) -> None:
    root = write_repository({**files, instruction: "# rules\n"})

    assert find_check(audit_checkout(root), rules.INSTRUCTIONS_FOR_EACH_AGENT.id).is_passing


def test_a_new_coding_agent_without_instructions_fails(write_repository: WriteRepository) -> None:
    root = write_repository({".gemini/settings.json": "{}"})

    check = find_check(audit_checkout(root), rules.INSTRUCTIONS_FOR_EACH_AGENT.id)

    assert not check.is_passing
    assert "gemini_cli" in check.detail


def test_a_qodo_reviewer_needs_its_configuration(write_repository: WriteRepository) -> None:
    root = write_repository({".pr_agent.toml": "[config]\n"})

    assert find_check(audit_checkout(root), rules.REVIEWER_CONFIGURED.id).is_passing


def test_empty_languages_are_detected_from_the_checkout(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({"go.mod": "module x\n"})
    audit_input = AuditInput(
        repository="owner/name",
        checkout_directory=root,
        harness_files=(),
        detected_tools=(),
        languages=frozenset(),
    )

    audit = build_harness_audit(audit_input)

    assert not find_check(audit, rules.LINTER_CONFIGURED.id).is_passing
