from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import locations
from antibody.harness.language.schema import LanguagePack, ToolSpec

PACK = LanguagePack(
    is_primary=False,
    tools=(
        ToolSpec(
            tool=ToolName.CODERABBIT,
            category=ToolCategory.REVIEWER,
            marker_patterns=(locations.CODERABBIT_FILE,),
        ),
        ToolSpec(
            tool=ToolName.GREPTILE,
            category=ToolCategory.REVIEWER,
            marker_patterns=(locations.GREPTILE_FILE, locations.GREPTILE_TREE),
        ),
        ToolSpec(
            tool=ToolName.COPILOT,
            category=ToolCategory.REVIEWER,
            marker_patterns=(
                locations.COPILOT_INSTRUCTIONS_FILE,
                locations.COPILOT_INSTRUCTIONS_TREE,
                locations.COPILOT_PROMPTS_TREE,
                locations.COPILOT_CHATMODES_TREE,
                locations.COPILOT_AGENTS_TREE,
                locations.COPILOT_SETUP_FILE,
                r"\.github/workflows/copilot-setup-steps\.ya?ml",
            ),
        ),
        ToolSpec(
            tool=ToolName.CURSOR_BUGBOT,
            category=ToolCategory.REVIEWER,
            marker_patterns=(locations.BUGBOT_FILE,),
        ),
        ToolSpec(
            tool=ToolName.QODO,
            category=ToolCategory.REVIEWER,
            marker_patterns=(locations.QODO_FILE, locations.QODO_TREE),
        ),
        ToolSpec(
            tool=ToolName.SOURCERY,
            category=ToolCategory.REVIEWER,
            marker_patterns=(locations.SOURCERY_FILE,),
        ),
        ToolSpec(tool=ToolName.GRAPHITE, category=ToolCategory.REVIEWER),
        ToolSpec(
            tool=ToolName.CLAUDE_CODE,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(locations.CLAUDE_FILE, r"\.claude/.+"),
        ),
        ToolSpec(
            tool=ToolName.CODEX,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(locations.AGENTS_FILE, r"\.codex/.+"),
        ),
        ToolSpec(
            tool=ToolName.CURSOR,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(r"\.cursor/.+", locations.CURSOR_RULES_FILE),
        ),
        ToolSpec(
            tool=ToolName.PI,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(r"\.pi/.+",),
        ),
        ToolSpec(
            tool=ToolName.GEMINI_CLI,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(locations.GEMINI_FILE, locations.GEMINI_SETTINGS_FILE),
        ),
        ToolSpec(
            tool=ToolName.WINDSURF,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(locations.WINDSURF_RULES_FILE, r"\.windsurf/.+"),
        ),
        ToolSpec(
            tool=ToolName.CLINE,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(locations.CLINE_RULES_FILE, r"\.clinerules/.+"),
        ),
        ToolSpec(
            tool=ToolName.KIRO,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(r"\.kiro/.+",),
        ),
        ToolSpec(
            tool=ToolName.ZED,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(locations.ZED_RULES_FILE, r"\.zed/.+"),
        ),
        ToolSpec(
            tool=ToolName.AIDER,
            category=ToolCategory.CODING_AGENT,
            marker_patterns=(locations.CONVENTIONS_FILE, locations.ANYWHERE + r"\.aider[^/]*"),
        ),
    ),
)
