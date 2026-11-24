ANYWHERE = r"(?:.*/)?"
TEXT_EXTENSIONS = r"(?:md|mdc|ya?ml)"
TEXT_FILE_IN_TREE = r"/(?:.+/)?[^/]+\." + TEXT_EXTENSIONS
SCRIPT_EXTENSIONS = r"(?:sh|ts|js|py|mjs)"
CONFIGURATION_SCRIPT_EXTENSIONS = r"(?:js|mjs|cjs|ts|mts|cts)"

AGENTS_FILE = ANYWHERE + r"AGENTS\.md"
CLAUDE_FILE = ANYWHERE + r"CLAUDE\.md"
GEMINI_FILE = ANYWHERE + r"GEMINI\.md"
CONVENTIONS_FILE = ANYWHERE + r"CONVENTIONS\.md"
CURSOR_RULES_FILE = r"\.cursorrules"
WINDSURF_RULES_FILE = r"\.windsurfrules"

CLAUDE_RULES_TREE = r"\.claude/rules" + TEXT_FILE_IN_TREE
CLAUDE_SKILLS_TREE = r"\.claude/skills" + TEXT_FILE_IN_TREE
CLAUDE_COMMANDS_TREE = r"\.claude/commands" + TEXT_FILE_IN_TREE
CLAUDE_AGENTS_TREE = r"\.claude/agents" + TEXT_FILE_IN_TREE
AGENTS_SKILLS_TREE = r"\.agents/skills" + TEXT_FILE_IN_TREE
AGENTS_TREE = r"\.agents" + TEXT_FILE_IN_TREE
CURSOR_RULES_TREE = r"\.cursor/rules" + TEXT_FILE_IN_TREE
PI_TREE = r"\.pi" + TEXT_FILE_IN_TREE
ROOT_RULES_TREE = r"rules" + TEXT_FILE_IN_TREE
LINT_RULES_TREE = r"lint/rules" + TEXT_FILE_IN_TREE
AST_GREP_TREE = r"\.ast-grep" + TEXT_FILE_IN_TREE
SEMGREP_TREE = r"\.semgrep" + TEXT_FILE_IN_TREE
SEMGREP_FILE = r"\.semgrep\.ya?ml"
AST_GREP_FILE = r"sgconfig\.ya?ml"

INSTRUCTION_TREE_ROOTS = (
    r"\.agents",
    r"\.claude/skills",
    r"\.claude/rules",
    r"\.claude/commands",
    r"\.claude/agents",
    r"\.cursor/rules",
    r"\.pi",
    r"rules",
    r"lint/rules",
    r"\.ast-grep",
    r"\.semgrep",
    r"\.windsurf",
    r"\.clinerules",
    r"\.kiro",
    r"\.qodo",
    r"\.gemini",
    r"\.github/prompts",
    r"\.github/chatmodes",
    r"\.github/agents",
    r"\.github/instructions",
)

COPILOT_INSTRUCTIONS_FILE = r"\.github/copilot-instructions\.md"
COPILOT_INSTRUCTIONS_TREE = r"\.github/instructions/(?:.+/)?[^/]+\.instructions\.md"
COPILOT_PROMPTS_TREE = r"\.github/prompts/(?:.+/)?[^/]+\.md"
COPILOT_CHATMODES_TREE = r"\.github/chatmodes/(?:.+/)?[^/]+\.md"
COPILOT_AGENTS_TREE = r"\.github/agents/(?:.+/)?[^/]+\.md"
WINDSURF_RULES_TREE = r"\.windsurf/rules" + TEXT_FILE_IN_TREE
CLINE_RULES_FILE = r"\.clinerules"
CLINE_RULES_TREE = r"\.clinerules/(?:.+/)?[^/]+\.(?:md|txt)"
KIRO_STEERING_TREE = r"\.kiro/steering" + TEXT_FILE_IN_TREE
ZED_RULES_FILE = r"\.rules"
QODO_FILE = r"\.pr_agent\.toml"
QODO_TREE = r"\.qodo/(?:.+/)?[^/]+\.(?:md|toml|ya?ml)"
GEMINI_SETTINGS_FILE = r"\.gemini/settings\.json"

ESLINT_FILE = (
    ANYWHERE
    + r"(?:eslint\.config\."
    + CONFIGURATION_SCRIPT_EXTENSIONS
    + r"|\.eslintrc(?:\.(?:js|cjs|json|ya?ml))?)"
)
BIOME_FILE = ANYWHERE + r"biome\.jsonc?"
OXLINT_FILE = ANYWHERE + r"(?:\.oxlintrc|oxlint)\.json"
RUFF_FILE = ANYWHERE + r"\.?ruff\.toml"
PRETTIER_FILE = (
    ANYWHERE
    + r"(?:\.prettierrc(?:\.(?:json|json5|ya?ml|toml|js|cjs|mjs))?"
    + r"|prettier\.config\."
    + CONFIGURATION_SCRIPT_EXTENSIONS
    + r")"
)
TYPESCRIPT_FILE = ANYWHERE + r"(?:tsconfig(?:\.[^/]+)?|jsconfig)\.json"
DEPENDENCY_CRUISER_FILE = ANYWHERE + r"\.dependency-cruiser\.(?:js|cjs|mjs|json|ya?ml)"
IMPORT_LINTER_FILE = ANYWHERE + r"(?:\.importlinter|importlinter\.ini)"

CODERABBIT_FILE = r"\.coderabbit\.ya?ml"
GREPTILE_FILE = r"greptile\.json"
GREPTILE_TREE = r"\.greptile/.+"
BUGBOT_FILE = r"\.cursor/BUGBOT\.md"
GEMINI_STYLEGUIDE_FILE = r"\.gemini/styleguide\.md"
GEMINI_CONFIGURATION_FILE = r"\.gemini/config\.ya?ml"
SOURCERY_FILE = r"\.sourcery\.ya?ml"
PULL_REQUEST_TEMPLATE_FILE = r"\.github/pull_request_template\.md"
PULL_REQUEST_TEMPLATE_TREE = r"\.github/PULL_REQUEST_TEMPLATE/[^/]+\.md"
MEMORY_FILE = r"\.antibody/memory\.md"

LEFTHOOK_FILE = r"\.?lefthook\.ya?ml"
PRE_COMMIT_FILE = ANYWHERE + r"\.pre-commit-config\.ya?ml"
HUSKY_TREE = r"\.husky/[^/_.][^/.]*"
CLAUDE_HOOKS_TREE = r"\.claude/hooks/[^/]+\.(?:md|json|ya?ml)"
CURSOR_HOOKS_FILE = r"\.cursor/hooks\.json"
CHECK_SCRIPT_FILE = r"scripts/(?:check|verify)(?:-[A-Za-z0-9]+)?\." + SCRIPT_EXTENSIONS
LINT_RULE_CODE_FILE = (
    r"(?:lint/rules|eslint-rules|\.eslint/rules|oxlint/rules)/(?:.+/)?[^/]+\.(?:js|mjs|ts|py)"
)
COPILOT_SETUP_FILE = r"\.github/copilot-setup-steps\.ya?ml"
CODEX_SETUP_FILE = r"\.codex/setup\.sh"
CURSOR_ENVIRONMENT_FILE = r"\.cursor/environment\.json"
WORKFLOW_FILE = r"\.github/workflows/[^/]+\.ya?ml"
ANTIBODY_WORKFLOW_FILE = r"\.github/workflows/antibody\.ya?ml"

CLAUDE_SETTINGS_FILE = ANYWHERE + r"\.claude/settings\.json"
CLAUDE_LOCAL_SETTINGS_FILE = ANYWHERE + r"\.claude/settings\.[^/]+\.json"
CODEX_CONFIGURATION_FILE = r"\.codex/(?:.+/)?[^/]+\.(?:toml|json|ya?ml)"
MCP_FILE = ANYWHERE + r"\.?mcp\.json"
AGENT_IGNORE_FILE = ANYWHERE + r"\.(?:cursor|ai|codeium)ignore"
ENVIRONMENT_EXAMPLE_FILE = ANYWHERE + r"\.env\.example"
