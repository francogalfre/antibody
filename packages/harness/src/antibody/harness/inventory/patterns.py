from antibody.contracts.harness.enums import HarnessFileKind
from antibody.harness.allowlist.patterns import HARNESS_TEXT_EXTENSIONS

KIND_PATTERNS: tuple[tuple[str, HarnessFileKind], ...] = (
    (r"(?:.*/)?AGENTS\.md", HarnessFileKind.AGENTS_INSTRUCTIONS),
    (r"(?:.*/)?CLAUDE\.md", HarnessFileKind.CLAUDE_INSTRUCTIONS),
    (r"(?:.*/)?GEMINI\.md", HarnessFileKind.GEMINI_INSTRUCTIONS),
    (r"(?:.*/)?CONVENTIONS\.md", HarnessFileKind.CONVENTIONS_INSTRUCTIONS),
    (r"\.cursorrules", HarnessFileKind.CURSOR_RULE),
    (r"\.windsurfrules", HarnessFileKind.WINDSURF_RULE),
    (r"\.claude/rules/(?:.+/)?[^/]+\." + HARNESS_TEXT_EXTENSIONS, HarnessFileKind.CLAUDE_RULE),
    (r"\.claude/skills/(?:.+/)?[^/]+\." + HARNESS_TEXT_EXTENSIONS, HarnessFileKind.SKILL),
    (r"\.agents/(?:.+/)?[^/]+\." + HARNESS_TEXT_EXTENSIONS, HarnessFileKind.SKILL),
    (r"\.cursor/rules/(?:.+/)?[^/]+\." + HARNESS_TEXT_EXTENSIONS, HarnessFileKind.CURSOR_RULE),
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
