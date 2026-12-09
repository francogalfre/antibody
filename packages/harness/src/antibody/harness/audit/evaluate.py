from collections.abc import Callable

from antibody.harness.audit import rules
from antibody.harness.audit.agents import evaluate_agent_entry_points
from antibody.harness.audit.automation import (
    evaluate_ci_runs_checks,
    evaluate_git_hooks_run_checks,
    evaluate_one_check_command,
)
from antibody.harness.audit.context import (
    evaluate_environment_documented,
    evaluate_memory_exists,
    evaluate_permissions_configured,
    evaluate_reviewer_configured,
    evaluate_shared_memory_referenced,
)
from antibody.harness.audit.instructions import (
    evaluate_instructions_are_short,
    evaluate_instructions_for_each_agent,
    evaluate_skills_or_commands_exist,
    evaluate_verify_command_documented,
)
from antibody.harness.audit.schema import AuditInput, AuditRule, RuleOutcome
from antibody.harness.audit.scoped import evaluate_scoped_rules_exist
from antibody.harness.audit.structure import evaluate_structural_rules
from antibody.harness.audit.tooling import (
    evaluate_enforced_boundaries,
    evaluate_formatter,
    evaluate_linter,
    evaluate_strict_types,
    evaluate_test_runner,
)

EVALUATORS: dict[str, Callable[[AuditInput], RuleOutcome]] = {
    rules.STRICT_TYPES.id: evaluate_strict_types,
    rules.ENFORCED_BOUNDARIES.id: evaluate_enforced_boundaries,
    rules.LINTER_CONFIGURED.id: evaluate_linter,
    rules.FORMATTER_CONFIGURED.id: evaluate_formatter,
    rules.STRUCTURAL_RULES_CONFIGURED.id: evaluate_structural_rules,
    rules.ONE_CHECK_COMMAND.id: evaluate_one_check_command,
    rules.TEST_RUNNER_CONFIGURED.id: evaluate_test_runner,
    rules.GIT_HOOKS_RUN_CHECKS.id: evaluate_git_hooks_run_checks,
    rules.CI_RUNS_CHECKS.id: evaluate_ci_runs_checks,
    rules.SKILLS_OR_COMMANDS_EXIST.id: evaluate_skills_or_commands_exist,
    rules.INSTRUCTIONS_FOR_EACH_AGENT.id: evaluate_instructions_for_each_agent,
    rules.AGENT_ENTRY_POINTS.id: evaluate_agent_entry_points,
    rules.VERIFY_COMMAND_DOCUMENTED.id: evaluate_verify_command_documented,
    rules.SCOPED_RULES_EXIST.id: evaluate_scoped_rules_exist,
    rules.INSTRUCTIONS_ARE_SHORT.id: evaluate_instructions_are_short,
    rules.PERMISSIONS_CONFIGURED.id: evaluate_permissions_configured,
    rules.ENVIRONMENT_DOCUMENTED.id: evaluate_environment_documented,
    rules.REVIEWER_CONFIGURED.id: evaluate_reviewer_configured,
    rules.MEMORY_EXISTS.id: evaluate_memory_exists,
    rules.SHARED_MEMORY_REFERENCED.id: evaluate_shared_memory_referenced,
}


def evaluate_rule(rule: AuditRule, audit_input: AuditInput) -> RuleOutcome:
    """Run the evaluator that belongs to a rule.

    Args:
        rule: The rule of a healthy harness.
        audit_input: The repository inventory, detection and checkout.

    Returns:
        Whether the rule passes, why, and the paths that prove it.
    """
    return EVALUATORS[rule.id](audit_input)
