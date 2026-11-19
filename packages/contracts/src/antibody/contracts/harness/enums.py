from enum import StrEnum


class HarnessFileKind(StrEnum):
    AGENTS_INSTRUCTIONS = "agents_instructions"
    CLAUDE_INSTRUCTIONS = "claude_instructions"
    CLAUDE_RULE = "claude_rule"
    GEMINI_INSTRUCTIONS = "gemini_instructions"
    CONVENTIONS_INSTRUCTIONS = "conventions_instructions"
    PI_INSTRUCTIONS = "pi_instructions"
    SKILL = "skill"
    COMMAND = "command"
    SUBAGENT = "subagent"
    CURSOR_RULE = "cursor_rule"
    WINDSURF_RULE = "windsurf_rule"
    COPILOT_INSTRUCTIONS = "copilot_instructions"
    LINT_CONFIGURATION = "lint_configuration"
    FORMAT_CONFIGURATION = "format_configuration"
    TYPE_CONFIGURATION = "type_configuration"
    BOUNDARY_CONFIGURATION = "boundary_configuration"
    CHECK_SCRIPT = "check_script"
    GIT_HOOK = "git_hook"
    AGENT_HOOK = "agent_hook"
    CI_WORKFLOW = "ci_workflow"
    AGENT_PERMISSIONS = "agent_permissions"
    MCP_CONFIGURATION = "mcp_configuration"
    ENVIRONMENT_SETUP = "environment_setup"
    REVIEWER_CONFIGURATION = "reviewer_configuration"
    PULL_REQUEST_TEMPLATE = "pull_request_template"
    MEMORY = "memory"


class HarnessLayer(StrEnum):
    TYPES_AND_STRUCTURE = "types_and_structure"
    LINT_AND_FORMAT = "lint_and_format"
    VERIFICATION = "verification"
    HOOKS_AND_CI = "hooks_and_ci"
    SKILLS_AND_COMMANDS = "skills_and_commands"
    INSTRUCTIONS = "instructions"
    PERMISSIONS_AND_CONTEXT = "permissions_and_context"
    ENVIRONMENT = "environment"
    REVIEWERS = "reviewers"
    MEMORY = "memory"


class RiskTier(StrEnum):
    STANDARD = "standard"
    SENSITIVE = "sensitive"
    REPORT_ONLY = "report_only"
    NEVER = "never"
