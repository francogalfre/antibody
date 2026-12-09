from antibody.contracts.configuration.enums import SupportedAgent
from antibody.harness.audit.entries import (
    AGENTS_IMPORT_PATTERN,
    CLAUDE_ENTRY_PATHS,
    COPILOT_ENTRY_PATH,
    CURSOR_RULES_PREFIX,
    ENTRY_POINT_DESCRIPTIONS,
    PI_ENTRY_PATHS,
    SHARED_INSTRUCTIONS_PATH,
)
from antibody.harness.audit.schema import AuditInput, RuleOutcome


def _has_claude_entry_point(audit_input: AuditInput) -> bool:
    paths = {file.path for file in audit_input.harness_files}
    entries = [file for file in audit_input.harness_files if file.path in CLAUDE_ENTRY_PATHS]

    if not entries:
        return False

    if SHARED_INSTRUCTIONS_PATH not in paths:
        return True

    return any(AGENTS_IMPORT_PATTERN.search(file.content) for file in entries)


def _has_entry_point(agent: SupportedAgent, audit_input: AuditInput) -> bool:
    paths = {file.path for file in audit_input.harness_files}

    if agent is SupportedAgent.CLAUDE_CODE:
        return _has_claude_entry_point(audit_input)

    if agent is SupportedAgent.CODEX:
        return SHARED_INSTRUCTIONS_PATH in paths

    if agent is SupportedAgent.CURSOR:
        return any(path.startswith(CURSOR_RULES_PREFIX) for path in paths)

    if agent is SupportedAgent.COPILOT:
        return COPILOT_ENTRY_PATH in paths

    return any(path in paths for path in PI_ENTRY_PATHS)


def evaluate_agent_entry_points(audit_input: AuditInput) -> RuleOutcome:
    """Check that every declared coding agent has the files it reads at its entry points."""
    missing = tuple(
        f"{agent.value} needs {ENTRY_POINT_DESCRIPTIONS[agent]}"
        for agent in audit_input.supported_agents
        if not _has_entry_point(agent, audit_input)
    )

    if missing:
        return RuleOutcome(is_passing=False, detail=f"Missing entry points: {'; '.join(missing)}.")

    return RuleOutcome(is_passing=True, detail="Every declared coding agent has its entry points.")
