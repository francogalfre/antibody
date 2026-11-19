from enum import StrEnum


class HarnessFileKind(StrEnum):
    AGENTS_INSTRUCTIONS = "agents_instructions"
    CLAUDE_INSTRUCTIONS = "claude_instructions"
    CLAUDE_RULE = "claude_rule"
    GEMINI_INSTRUCTIONS = "gemini_instructions"
    CONVENTIONS_INSTRUCTIONS = "conventions_instructions"
    SKILL = "skill"
    CURSOR_RULE = "cursor_rule"
    WINDSURF_RULE = "windsurf_rule"
    COPILOT_INSTRUCTIONS = "copilot_instructions"
    REVIEWER_CONFIGURATION = "reviewer_configuration"
    MEMORY = "memory"
