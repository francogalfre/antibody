from antibody.contracts.harness.enums import HarnessFileKind

MINIMUM_SIMILARITY = 0.75
MAXIMUM_COVERAGES_PER_GROUP = 3
MAXIMUM_CHUNKS = 300
MINIMUM_CHUNK_CHARACTERS = 20
MAXIMUM_CHUNK_CHARACTERS = 500
CHUNK_SEPARATOR = "\n\n"
ENFORCED_KINDS = frozenset(
    {
        HarnessFileKind.LINT_CONFIGURATION,
        HarnessFileKind.FORMAT_CONFIGURATION,
        HarnessFileKind.TYPE_CONFIGURATION,
        HarnessFileKind.BOUNDARY_CONFIGURATION,
        HarnessFileKind.CHECK_SCRIPT,
        HarnessFileKind.GIT_HOOK,
        HarnessFileKind.AGENT_HOOK,
        HarnessFileKind.CI_WORKFLOW,
    }
)
INSTRUCTION_KINDS = frozenset(
    {
        HarnessFileKind.AGENTS_INSTRUCTIONS,
        HarnessFileKind.CLAUDE_INSTRUCTIONS,
        HarnessFileKind.CLAUDE_RULE,
        HarnessFileKind.GEMINI_INSTRUCTIONS,
        HarnessFileKind.CONVENTIONS_INSTRUCTIONS,
        HarnessFileKind.PI_INSTRUCTIONS,
        HarnessFileKind.CURSOR_RULE,
        HarnessFileKind.WINDSURF_RULE,
        HarnessFileKind.COPILOT_INSTRUCTIONS,
    }
)
COVERING_KINDS = INSTRUCTION_KINDS | ENFORCED_KINDS
REFERENCE_FOLDER_NAMES = frozenset({"references", "reference"})
