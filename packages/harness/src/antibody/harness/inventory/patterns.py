from antibody.contracts.harness.enums import HarnessFileKind

KIND_PATTERNS: tuple[tuple[str, HarnessFileKind], ...] = (
    (r"(?:.*/)?AGENTS\.md", HarnessFileKind.AGENTS_INSTRUCTIONS),
    (r"(?:.*/)?CLAUDE\.md", HarnessFileKind.CLAUDE_INSTRUCTIONS),
    (r"\.claude/rules/.+", HarnessFileKind.CLAUDE_RULE),
    (r"\.claude/skills/.+", HarnessFileKind.SKILL),
    (r"\.agents/.+", HarnessFileKind.SKILL),
    (r"\.cursor/rules/.+", HarnessFileKind.CURSOR_RULE),
    (r"\.github/copilot-instructions\.md", HarnessFileKind.COPILOT_INSTRUCTIONS),
    (r"\.github/instructions/[^/]+\.instructions\.md", HarnessFileKind.COPILOT_INSTRUCTIONS),
    (r"\.coderabbit\.ya?ml", HarnessFileKind.REVIEWER_CONFIGURATION),
    (r"greptile\.json", HarnessFileKind.REVIEWER_CONFIGURATION),
    (r"\.greptile/.+", HarnessFileKind.REVIEWER_CONFIGURATION),
    (r"\.gemini/styleguide\.md", HarnessFileKind.REVIEWER_CONFIGURATION),
    (r"\.gemini/config\.ya?ml", HarnessFileKind.REVIEWER_CONFIGURATION),
    (r"\.sourcery\.ya?ml", HarnessFileKind.REVIEWER_CONFIGURATION),
    (r"\.antibody/memory\.md", HarnessFileKind.MEMORY),
)

SKIPPED_DIRECTORY_NAMES: frozenset[str] = frozenset(
    {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target"}
)
