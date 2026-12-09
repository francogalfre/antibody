from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.audit.kinds import AGENT_INSTRUCTION_KINDS, INSTRUCTION_KINDS, SKILL_KINDS
from antibody.harness.audit.limits import EVIDENCE_PATH_LIMIT, INSTRUCTION_LINE_BUDGET
from antibody.harness.audit.patterns import DOCUMENTED_COMMAND_PATTERN
from antibody.harness.audit.schema import AuditInput, RuleOutcome
from antibody.harness.audit.select import build_outcome, select_files, select_tools_in_category


def _list_missing_agents(audit_input: AuditInput) -> tuple[ToolName, ...]:
    present_kinds = {file.kind for file in audit_input.harness_files}
    agents = tuple(
        tool.name for tool in select_tools_in_category(audit_input, ToolCategory.CODING_AGENT)
    )

    return tuple(
        agent
        for agent in agents or (ToolName.CODEX,)
        if present_kinds.isdisjoint(AGENT_INSTRUCTION_KINDS[agent])
    )


def evaluate_instructions_for_each_agent(audit_input: AuditInput) -> RuleOutcome:
    """Check that every detected coding agent has an instruction file it reads."""
    missing_agents = _list_missing_agents(audit_input)
    paths = tuple(file.path for file in select_files(audit_input, INSTRUCTION_KINDS))

    if missing_agents:
        names = ", ".join(agent.value for agent in missing_agents)

        return RuleOutcome(is_passing=False, detail=f"No instruction file for: {names}.")

    return RuleOutcome(
        is_passing=True,
        detail="Every coding agent has an instruction file.",
        evidence_paths=paths[:EVIDENCE_PATH_LIMIT],
    )


def evaluate_instructions_are_short(audit_input: AuditInput) -> RuleOutcome:
    """Check that instruction files exist and stay under the line budget."""
    files = select_files(audit_input, INSTRUCTION_KINDS)
    long_paths = tuple(
        file.path for file in files if len(file.content.splitlines()) > INSTRUCTION_LINE_BUDGET
    )

    if not files:
        return RuleOutcome(is_passing=False, detail="No instruction file exists to measure.")

    if long_paths:
        detail = f"Over {INSTRUCTION_LINE_BUDGET} lines: {', '.join(long_paths)}."

        return RuleOutcome(is_passing=False, detail=detail, evidence_paths=long_paths)

    return RuleOutcome(
        is_passing=True,
        detail=f"Every instruction file is within {INSTRUCTION_LINE_BUDGET} lines.",
        evidence_paths=tuple(file.path for file in files)[:EVIDENCE_PATH_LIMIT],
    )


def evaluate_skills_or_commands_exist(audit_input: AuditInput) -> RuleOutcome:
    """Check that repository skills, commands or subagents exist."""
    files = select_files(audit_input, SKILL_KINDS)

    return build_outcome(
        tuple(file.path for file in files),
        "Repository skills, commands or subagents exist.",
        "No repository skill, command or subagent definition was found.",
    )


def evaluate_verify_command_documented(audit_input: AuditInput) -> RuleOutcome:
    """Check that an instruction file spells out the command that verifies a change."""
    files = select_files(audit_input, INSTRUCTION_KINDS)
    documented_paths = tuple(
        file.path for file in files if DOCUMENTED_COMMAND_PATTERN.search(file.content)
    )

    return build_outcome(
        documented_paths,
        "An instruction file documents the exact verify command.",
        "No instruction file names the command that lints, type checks or tests a change."
        " Agents guess it and push code that fails CI.",
    )
