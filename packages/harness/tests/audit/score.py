from collections.abc import Callable
from pathlib import Path

import pytest

from antibody.contracts.audit.schema import AuditCheck, HarnessAudit
from antibody.contracts.harness.enums import HarnessLayer
from antibody.harness.audit import rules
from antibody.harness.audit.build import build_harness_audit
from antibody.harness.audit.limits import INSTRUCTION_LINE_BUDGET
from antibody.harness.audit.rules import RULES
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


def test_rule_weights_sum_to_one_hundred() -> None:
    assert sum(rule.weight for rule in RULES) == 100


def test_every_harness_layer_has_a_rule() -> None:
    assert {rule.layer for rule in RULES} == set(HarnessLayer)


def test_rule_ids_are_unique() -> None:
    assert len({rule.id for rule in RULES}) == len(RULES)


def test_a_healthy_repository_passes_every_check_and_scores_one_hundred(
    healthy_repository: Path,
) -> None:
    audit = audit_checkout(healthy_repository)

    assert [check.id for check in audit.checks] == [rule.id for rule in RULES]
    assert all(check.is_passing for check in audit.checks), [
        check.id for check in audit.checks if not check.is_passing
    ]
    assert audit.score == 100
    assert audit.repository == "owner/name"


def test_a_bare_repository_fails_everything_but_the_vacuous_reviewer_rule(
    bare_repository: Path,
) -> None:
    audit = audit_checkout(bare_repository)

    passing = {check.id for check in audit.checks if check.is_passing}

    vacuous = {
        rules.REVIEWER_CONFIGURED.id,
        rules.AGENT_ENTRY_POINTS.id,
        rules.SCOPED_RULES_EXIST.id,
    }

    assert passing == vacuous
    assert audit.score == sum(rule.weight for rule in RULES if rule.id in vacuous)
    assert audit.harness_paths == ()
    assert audit.detected_tools == ()


def test_harness_paths_are_sorted(healthy_repository: Path) -> None:
    audit = audit_checkout(healthy_repository)

    assert list(audit.harness_paths) == sorted(audit.harness_paths)
    assert "AGENTS.md" in audit.harness_paths


def test_each_check_carries_its_rule_layer_and_title(healthy_repository: Path) -> None:
    audit = audit_checkout(healthy_repository)

    for rule, check in zip(RULES, audit.checks, strict=True):
        assert (check.layer, check.title) == (rule.layer, rule.title)


def test_removing_one_rule_lowers_the_score_by_its_weight(
    healthy_repository: Path,
) -> None:
    (healthy_repository / ".antibody" / "memory.md").unlink()

    audit = audit_checkout(healthy_repository)

    assert not find_check(audit, rules.MEMORY_EXISTS.id).is_passing
    assert audit.score == 100 - rules.MEMORY_EXISTS.weight


@pytest.mark.parametrize(
    ("tsconfig", "is_strict"),
    [
        ('{"compilerOptions": {"strict": true}}', True),
        ('{"compilerOptions": {"strict": false}}', False),
        ('{"compilerOptions": {}}', False),
        ("{broken", False),
        ('{\n  // comment\n  "compilerOptions": {"strict": true, /* x */},\n}', True),
        ('{"compilerOptions": {"paths": {"@/*": ["//x/*"]}, "strict": true}}', True),
    ],
)
def test_typescript_strictness_is_read_from_tsconfig(
    write_repository: WriteRepository, tsconfig: str, *, is_strict: bool
) -> None:
    root = write_repository({"tsconfig.json": tsconfig})

    assert find_check(audit_checkout(root), rules.STRICT_TYPES.id).is_passing == is_strict


@pytest.mark.parametrize(
    ("pyproject", "is_strict"),
    [
        ('[tool.pyright]\ntypeCheckingMode = "strict"\n', True),
        ('[tool.pyright]\ntypeCheckingMode = "basic"\n', False),
        ("[tool.pyright]\n", False),
        ("[tool.mypy]\nstrict = true\n", True),
        ("[tool.mypy]\nstrict = false\n", False),
        ("[tool.mypy]\n", False),
        ("[[[ nope", False),
    ],
)
def test_python_strictness_is_read_from_pyproject(
    write_repository: WriteRepository, pyproject: str, *, is_strict: bool
) -> None:
    root = write_repository({"pyproject.toml": pyproject})

    assert find_check(audit_checkout(root), rules.STRICT_TYPES.id).is_passing == is_strict


@pytest.mark.parametrize(
    "files",
    [
        {"scripts/check.sh": "echo"},
        {"package.json": '{"scripts": {"verify": "x"}}'},
        {"package.json": '{"scripts": {"validate": "x"}}'},
        {"Makefile": "build:\n\tx\ncheck:\n\ty\n"},
        {"justfile": "verify: \n  x\n"},
    ],
)
def test_one_check_command_is_found_in_every_supported_place(
    write_repository: WriteRepository, files: dict[str, str]
) -> None:
    root = write_repository(files)

    assert find_check(audit_checkout(root), rules.ONE_CHECK_COMMAND.id).is_passing


@pytest.mark.parametrize(
    "files",
    [
        {"package.json": '{"scripts": {"build": "x"}}'},
        {"Makefile": "build:\n\tx\n"},
        {"package.json": "{broken"},
    ],
)
def test_one_check_command_is_missing_without_a_check_entry(
    write_repository: WriteRepository, files: dict[str, str]
) -> None:
    root = write_repository(files)

    assert not find_check(audit_checkout(root), rules.ONE_CHECK_COMMAND.id).is_passing


def test_git_hooks_that_run_nothing_do_not_pass(write_repository: WriteRepository) -> None:
    root = write_repository(
        {"lefthook.yml": "pre-commit:\n  commands:\n    hello:\n      run: echo hi\n"}
    )

    assert not find_check(audit_checkout(root), rules.GIT_HOOKS_RUN_CHECKS.id).is_passing


def test_a_husky_hook_that_runs_tests_passes(write_repository: WriteRepository) -> None:
    root = write_repository({".husky/pre-push": "pytest\n"})

    assert find_check(audit_checkout(root), rules.GIT_HOOKS_RUN_CHECKS.id).is_passing


def test_a_workflow_that_runs_nothing_does_not_pass_ci(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({".github/workflows/deploy.yml": "steps:\n  - run: echo deploy\n"})

    assert not find_check(audit_checkout(root), rules.CI_RUNS_CHECKS.id).is_passing


def test_instructions_are_required_for_each_detected_agent(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({".claude/settings.json": "{}", "AGENTS.md": "# a\n"})

    check = find_check(audit_checkout(root), rules.INSTRUCTIONS_FOR_EACH_AGENT.id)

    assert not check.is_passing
    assert "claude_code" in check.detail


def test_cursor_is_satisfied_by_agents_instructions(write_repository: WriteRepository) -> None:
    root = write_repository({".cursor/environment.json": "{}", "AGENTS.md": "# a\n"})

    assert find_check(audit_checkout(root), rules.INSTRUCTIONS_FOR_EACH_AGENT.id).is_passing


def test_long_instruction_files_fail_the_short_rule(write_repository: WriteRepository) -> None:
    long_text = "line\n" * (INSTRUCTION_LINE_BUDGET + 1)
    root = write_repository({"AGENTS.md": long_text, "CLAUDE.md": "short\n"})

    check = find_check(audit_checkout(root), rules.INSTRUCTIONS_ARE_SHORT.id)

    assert not check.is_passing
    assert check.evidence_paths == ("AGENTS.md",)


def test_instructions_exactly_at_the_budget_pass(write_repository: WriteRepository) -> None:
    root = write_repository({"AGENTS.md": "line\n" * INSTRUCTION_LINE_BUDGET})

    assert find_check(audit_checkout(root), rules.INSTRUCTIONS_ARE_SHORT.id).is_passing


def test_a_detected_reviewer_without_its_configuration_fails(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({".github/workflows/copilot-setup-steps.yml": "steps: []\n"})

    check = find_check(audit_checkout(root), rules.REVIEWER_CONFIGURED.id)

    assert not check.is_passing
    assert "copilot" in check.detail


def test_import_linter_in_pyproject_counts_as_a_boundary(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({"pyproject.toml": '[tool.importlinter]\nroot_package = "x"\n'})

    check = find_check(audit_checkout(root), rules.ENFORCED_BOUNDARIES.id)

    assert check.is_passing
    assert check.evidence_paths == ("pyproject.toml",)


def test_evidence_paths_are_capped(write_repository: WriteRepository) -> None:
    root = write_repository({f"apps/a{number}/AGENTS.md": "# a\n" for number in range(30)})

    check = find_check(audit_checkout(root), rules.INSTRUCTIONS_FOR_EACH_AGENT.id)

    assert len(check.evidence_paths) == 10


def test_the_verify_command_must_be_written_in_an_instruction_file(
    write_repository: WriteRepository,
) -> None:
    undocumented = write_repository({"AGENTS.md": "# Rules\n\nBe careful.\n"})

    assert not find_check(
        audit_checkout(undocumented), rules.VERIFY_COMMAND_DOCUMENTED.id
    ).is_passing

    documented = write_repository({"AGENTS.md": "Run `uv run pytest` before pushing.\n"})

    assert find_check(audit_checkout(documented), rules.VERIFY_COMMAND_DOCUMENTED.id).is_passing


def build_several_areas() -> dict[str, str]:
    return {
        "apps/web/main.ts": "x\n",
        "apps/api/main.ts": "x\n",
        "packages/core/main.ts": "x\n",
        "AGENTS.md": "# a\n",
    }


def test_several_code_areas_without_scoped_rules_fail(write_repository: WriteRepository) -> None:
    root = write_repository(build_several_areas())

    check = find_check(audit_checkout(root), rules.SCOPED_RULES_EXIST.id)

    assert not check.is_passing
    assert "3 code areas" in check.detail


def test_a_scoped_rule_satisfies_several_code_areas(write_repository: WriteRepository) -> None:
    root = write_repository({**build_several_areas(), ".claude/rules/web.md": "# web\n"})

    check = find_check(audit_checkout(root), rules.SCOPED_RULES_EXIST.id)

    assert check.is_passing
    assert check.evidence_paths == (".claude/rules/web.md",)


def test_agents_need_a_pointer_to_the_memory_or_a_decision_log(
    write_repository: WriteRepository,
) -> None:
    missing = write_repository({"AGENTS.md": "# a\n", ".antibody/memory.md": "# m\n"})

    assert not find_check(audit_checkout(missing), rules.SHARED_MEMORY_REFERENCED.id).is_passing

    logged = write_repository({"docs/adr/0001-use-zod.md": "# adr\n"})

    assert find_check(audit_checkout(logged), rules.SHARED_MEMORY_REFERENCED.id).is_passing


def test_pointing_agents_at_the_memory_file_satisfies_the_audit(
    write_repository: WriteRepository,
) -> None:
    before = write_repository({"AGENTS.md": "# a\n", ".antibody/memory.md": "# m\n"})
    assert not find_check(audit_checkout(before), rules.SHARED_MEMORY_REFERENCED.id).is_passing

    after = write_repository({"AGENTS.md": "# a\n\nRead `.antibody/memory.md` before you start.\n"})

    assert find_check(audit_checkout(after), rules.SHARED_MEMORY_REFERENCED.id).is_passing
