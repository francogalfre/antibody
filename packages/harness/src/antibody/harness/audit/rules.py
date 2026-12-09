from antibody.contracts.harness.enums import HarnessLayer
from antibody.harness.audit.schema import AuditRule

STRICT_TYPES = AuditRule(
    id="strict_types",
    layer=HarnessLayer.TYPES_AND_STRUCTURE,
    title="Type checking is strict",
    weight=12,
)
ENFORCED_BOUNDARIES = AuditRule(
    id="enforced_boundaries",
    layer=HarnessLayer.TYPES_AND_STRUCTURE,
    title="Package boundaries are enforced by a tool",
    weight=5,
)
LINTER_CONFIGURED = AuditRule(
    id="linter_configured",
    layer=HarnessLayer.LINT_AND_FORMAT,
    title="A linter is configured",
    weight=12,
)
FORMATTER_CONFIGURED = AuditRule(
    id="formatter_configured",
    layer=HarnessLayer.LINT_AND_FORMAT,
    title="A formatter is configured",
    weight=5,
)
STRUCTURAL_RULES_CONFIGURED = AuditRule(
    id="structural_rules_configured",
    layer=HarnessLayer.LINT_AND_FORMAT,
    title="A structural rule engine is configured",
    weight=3,
)
ONE_CHECK_COMMAND = AuditRule(
    id="one_check_command",
    layer=HarnessLayer.VERIFICATION,
    title="One check command exists",
    weight=8,
)
TEST_RUNNER_CONFIGURED = AuditRule(
    id="test_runner_configured",
    layer=HarnessLayer.VERIFICATION,
    title="A test runner is configured",
    weight=8,
)
GIT_HOOKS_RUN_CHECKS = AuditRule(
    id="git_hooks_run_checks",
    layer=HarnessLayer.HOOKS_AND_CI,
    title="Git hooks run the checks",
    weight=8,
)
CI_RUNS_CHECKS = AuditRule(
    id="ci_runs_checks",
    layer=HarnessLayer.HOOKS_AND_CI,
    title="Continuous integration runs the checks",
    weight=8,
)
SKILLS_OR_COMMANDS_EXIST = AuditRule(
    id="skills_or_commands_exist",
    layer=HarnessLayer.SKILLS_AND_COMMANDS,
    title="Repository skills, commands or subagents exist",
    weight=6,
)
INSTRUCTIONS_FOR_EACH_AGENT = AuditRule(
    id="instructions_for_each_agent",
    layer=HarnessLayer.INSTRUCTIONS,
    title="An instruction file exists for each coding agent",
    weight=8,
)
AGENT_ENTRY_POINTS = AuditRule(
    id="agent_entry_points",
    layer=HarnessLayer.INSTRUCTIONS,
    title="Every declared coding agent has its entry points",
    weight=4,
)
INSTRUCTIONS_ARE_SHORT = AuditRule(
    id="instructions_are_short",
    layer=HarnessLayer.INSTRUCTIONS,
    title="Instruction files are short",
    weight=4,
)
PERMISSIONS_CONFIGURED = AuditRule(
    id="permissions_configured",
    layer=HarnessLayer.PERMISSIONS_AND_CONTEXT,
    title="Agent permissions or ignore files exist",
    weight=2,
)
ENVIRONMENT_DOCUMENTED = AuditRule(
    id="environment_documented",
    layer=HarnessLayer.ENVIRONMENT,
    title="Environment setup is documented for agents",
    weight=2,
)
REVIEWER_CONFIGURED = AuditRule(
    id="reviewer_configured",
    layer=HarnessLayer.REVIEWERS,
    title="A reviewer bot config exists when a bot is detected",
    weight=3,
)
MEMORY_EXISTS = AuditRule(
    id="memory_exists",
    layer=HarnessLayer.MEMORY,
    title="The memory file exists",
    weight=2,
)

RULES = (
    STRICT_TYPES,
    ENFORCED_BOUNDARIES,
    LINTER_CONFIGURED,
    FORMATTER_CONFIGURED,
    STRUCTURAL_RULES_CONFIGURED,
    ONE_CHECK_COMMAND,
    TEST_RUNNER_CONFIGURED,
    GIT_HOOKS_RUN_CHECKS,
    CI_RUNS_CHECKS,
    SKILLS_OR_COMMANDS_EXIST,
    INSTRUCTIONS_FOR_EACH_AGENT,
    AGENT_ENTRY_POINTS,
    INSTRUCTIONS_ARE_SHORT,
    PERMISSIONS_CONFIGURED,
    ENVIRONMENT_DOCUMENTED,
    REVIEWER_CONFIGURED,
    MEMORY_EXISTS,
)
