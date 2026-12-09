import re

from antibody.contracts.configuration.enums import SupportedAgent

AGENTS_IMPORT_PATTERN = re.compile(r"@\S*AGENTS\.md")
SHARED_INSTRUCTIONS_PATH = "AGENTS.md"
CLAUDE_ENTRY_PATHS = ("CLAUDE.md", ".claude/CLAUDE.md")
CURSOR_RULES_PREFIX = ".cursor/rules/"
COPILOT_ENTRY_PATH = ".github/copilot-instructions.md"
PI_ENTRY_PATHS = ("AGENTS.md", "CLAUDE.md")

ENTRY_POINT_DESCRIPTIONS: dict[SupportedAgent, str] = {
    SupportedAgent.CLAUDE_CODE: "CLAUDE.md importing AGENTS.md",
    SupportedAgent.CODEX: "AGENTS.md",
    SupportedAgent.CURSOR: ".cursor/rules/",
    SupportedAgent.COPILOT: ".github/copilot-instructions.md",
    SupportedAgent.PI: "AGENTS.md or CLAUDE.md",
}
