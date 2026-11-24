from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.tool.enums import ToolName

INSTRUCTION_KINDS = frozenset(
    {
        HarnessFileKind.AGENTS_INSTRUCTIONS,
        HarnessFileKind.CLAUDE_INSTRUCTIONS,
        HarnessFileKind.GEMINI_INSTRUCTIONS,
        HarnessFileKind.CONVENTIONS_INSTRUCTIONS,
        HarnessFileKind.PI_INSTRUCTIONS,
        HarnessFileKind.COPILOT_INSTRUCTIONS,
        HarnessFileKind.CURSOR_RULE,
        HarnessFileKind.WINDSURF_RULE,
    }
)

SKILL_KINDS = frozenset({HarnessFileKind.SKILL, HarnessFileKind.COMMAND, HarnessFileKind.SUBAGENT})

AGENT_INSTRUCTION_KINDS: dict[ToolName, frozenset[HarnessFileKind]] = {
    ToolName.CLAUDE_CODE: frozenset({HarnessFileKind.CLAUDE_INSTRUCTIONS}),
    ToolName.CODEX: frozenset({HarnessFileKind.AGENTS_INSTRUCTIONS}),
    ToolName.CURSOR: frozenset({HarnessFileKind.CURSOR_RULE, HarnessFileKind.AGENTS_INSTRUCTIONS}),
    ToolName.PI: frozenset({HarnessFileKind.PI_INSTRUCTIONS, HarnessFileKind.AGENTS_INSTRUCTIONS}),
    ToolName.GEMINI_CLI: frozenset(
        {HarnessFileKind.GEMINI_INSTRUCTIONS, HarnessFileKind.AGENTS_INSTRUCTIONS}
    ),
    ToolName.WINDSURF: frozenset(
        {HarnessFileKind.WINDSURF_RULE, HarnessFileKind.AGENTS_INSTRUCTIONS}
    ),
    ToolName.CLINE: frozenset(
        {HarnessFileKind.CONVENTIONS_INSTRUCTIONS, HarnessFileKind.AGENTS_INSTRUCTIONS}
    ),
    ToolName.KIRO: frozenset(
        {HarnessFileKind.CONVENTIONS_INSTRUCTIONS, HarnessFileKind.AGENTS_INSTRUCTIONS}
    ),
    ToolName.ZED: frozenset(
        {HarnessFileKind.CONVENTIONS_INSTRUCTIONS, HarnessFileKind.AGENTS_INSTRUCTIONS}
    ),
    ToolName.AIDER: frozenset({HarnessFileKind.CONVENTIONS_INSTRUCTIONS}),
}

REVIEWER_CONFIGURATION_KINDS: dict[ToolName, HarnessFileKind] = {
    ToolName.CODERABBIT: HarnessFileKind.REVIEWER_CONFIGURATION,
    ToolName.GREPTILE: HarnessFileKind.REVIEWER_CONFIGURATION,
    ToolName.CURSOR_BUGBOT: HarnessFileKind.REVIEWER_CONFIGURATION,
    ToolName.COPILOT: HarnessFileKind.COPILOT_INSTRUCTIONS,
    ToolName.QODO: HarnessFileKind.REVIEWER_CONFIGURATION,
    ToolName.SOURCERY: HarnessFileKind.REVIEWER_CONFIGURATION,
    ToolName.GRAPHITE: HarnessFileKind.REVIEWER_CONFIGURATION,
}

FORMATTING_TOOLS = frozenset({ToolName.PRETTIER, ToolName.BIOME, ToolName.RUFF})
