from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist import configs, locations
from antibody.harness.allowlist.enums import PathDenialReason

SOURCE_EXTENSIONS = (
    "py|pyi|js|jsx|mjs|cjs|ts|tsx|go|rs|java|kt|rb|php|c|cc|cpp|h|hpp|cs|swift"
    "|sh|bash|zsh|ps1|bat|cmd|vue|svelte|kts|scala|ex|exs|dart|lua|pl|tf|sql|groovy|zig"
)

EXECUTABLE_EXEMPTIONS = (
    locations.ESLINT_FILE,
    locations.PRETTIER_FILE,
    locations.DEPENDENCY_CRUISER_FILE,
    locations.CHECK_SCRIPT_FILE,
    locations.CODEX_SETUP_FILE,
    locations.LINT_RULE_CODE_FILE,
    configs.PHP_CS_FIXER_FILE,
    configs.CREDO_FILE,
)

INSTRUCTION_TREES = r"(?:" + "|".join(locations.INSTRUCTION_TREE_ROOTS) + r")"

FORBIDDEN_PATTERNS: dict[PathDenialReason, tuple[str, ...]] = {
    PathDenialReason.FORBIDDEN_WORKFLOW: (locations.ANYWHERE + r"\.github/workflows(?:/.*)?",),
    PathDenialReason.FORBIDDEN_HOOK: (
        locations.ANYWHERE + r"\.git(?:/.*)?",
        locations.ANYWHERE + r"\.githooks(?:/.*)?",
        locations.ANYWHERE + r"\.?lefthook-local\.(?:ya?ml|json|toml)",
        locations.ANYWHERE + r"\.?lefthook\.(?:json|toml)",
    ),
    PathDenialReason.FORBIDDEN_LOCKFILE: (
        locations.ANYWHERE + r"[^/]*\.lock",
        locations.ANYWHERE + r"bun\.lockb",
        locations.ANYWHERE + r"package-lock\.json",
        locations.ANYWHERE + r"npm-shrinkwrap\.json",
        locations.ANYWHERE + r"pnpm-lock\.yaml",
        locations.ANYWHERE + r"go\.(?:work\.)?sum",
        locations.ANYWHERE + r"packages\.lock\.json",
        locations.ANYWHERE + r"package\.resolved",
        locations.ANYWHERE + r"gradle\.lockfile",
        locations.ANYWHERE + r"\.terraform\.lock\.hcl",
    ),
    PathDenialReason.FORBIDDEN_MANIFEST: (
        locations.ANYWHERE + r"package\.json",
        locations.ANYWHERE + r"pyproject\.toml",
        locations.ANYWHERE + r"requirements[^/]*\.txt",
        locations.ANYWHERE + r"go\.mod",
        locations.ANYWHERE + r"cargo\.toml",
        locations.ANYWHERE + r"pipfile",
        locations.ANYWHERE + r"setup\.(?:py|cfg)",
        locations.ANYWHERE + r"gemfile",
        locations.ANYWHERE + r"composer\.json",
        locations.ANYWHERE + r"pom\.xml",
        locations.ANYWHERE + r"build\.gradle(?:\.kts)?",
        locations.ANYWHERE + r"deno\.json",
        locations.ANYWHERE + r"go\.work",
        locations.ANYWHERE + r".*\.(?:cs|fs|vb)proj",
        locations.ANYWHERE + r"directory\.packages\.props",
        locations.ANYWHERE + r"(?:settings|build)\.gradle(?:\.kts)?",
        locations.ANYWHERE + r"build\.sbt",
        locations.ANYWHERE + r"mix\.exs",
        locations.ANYWHERE + r"package\.swift",
        locations.ANYWHERE + r"pubspec\.ya?ml",
        locations.ANYWHERE + r".*\.gemspec",
    ),
    PathDenialReason.FORBIDDEN_CREDENTIAL: (
        locations.ANYWHERE + r"\.env(?:\.(?!example\Z).*)?",
        locations.ANYWHERE + r"\.envrc",
        r".*\.(?:pem|key|p12|pfx|jks|keystore)",
        locations.ANYWHERE + r"secrets?/.*",
        locations.ANYWHERE + r"id_(?:rsa|dsa|ecdsa|ed25519)(?:\.pub)?",
        locations.ANYWHERE + r"\.(?:npmrc|pypirc|netrc)",
    ),
    PathDenialReason.FORBIDDEN_ANTIBODY_PRIVATE: (
        locations.ANYWHERE + r"\.antibody/(?:config\.ya?ml|state\.json)",
    ),
    PathDenialReason.FORBIDDEN_SOURCE_CODE: (
        r"(?!(?:" + "|".join(EXECUTABLE_EXEMPTIONS) + r")\Z).*\.(?:" + SOURCE_EXTENSIONS + ")",
    ),
    PathDenialReason.FORBIDDEN_TEST: (
        locations.ANYWHERE + r"(?:tests?|__tests__|specs?)/.*",
        r".*\.(?:test|spec)\.[^/]+",
        locations.ANYWHERE + r"test_[^/]*",
        locations.ANYWHERE + r"[^/]*_test\.[^/]+",
    ),
    PathDenialReason.FORBIDDEN_VENDORED: (
        locations.ANYWHERE + r"(?:node_modules|vendor|\.venv|venv|dist|build)(?:/.*)?",
    ),
    PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE: (
        INSTRUCTION_TREES + r"/(?:.*/)?(?:hooks|scripts|bin|mcp)(?:/.*)?",
    ),
    PathDenialReason.FORBIDDEN_HOOK_CONFIGURATION: (
        INSTRUCTION_TREES + r"/(?:.*/)?[^/]*hooks\.json",
    ),
}

TIER_PATTERNS: dict[RiskTier, tuple[str, ...]] = {
    RiskTier.REPORT_ONLY: (
        locations.CLAUDE_LOCAL_SETTINGS_FILE,
        locations.GEMINI_SETTINGS_FILE,
        locations.CODEX_CONFIGURATION_FILE,
        locations.MCP_FILE,
        locations.AGENT_IGNORE_FILE,
        locations.ENVIRONMENT_EXAMPLE_FILE,
    ),
    RiskTier.SENSITIVE: (
        locations.CLAUDE_SETTINGS_FILE,
        locations.PRE_COMMIT_FILE,
        locations.LEFTHOOK_FILE,
        locations.HUSKY_TREE,
        locations.CLAUDE_HOOKS_TREE,
        locations.CURSOR_HOOKS_FILE,
        locations.CHECK_SCRIPT_FILE,
        locations.LINT_RULE_CODE_FILE,
        locations.COPILOT_SETUP_FILE,
        locations.CODEX_SETUP_FILE,
        locations.CURSOR_ENVIRONMENT_FILE,
    ),
    RiskTier.STANDARD: (
        locations.AGENTS_FILE,
        locations.CLAUDE_FILE,
        locations.GEMINI_FILE,
        locations.CONVENTIONS_FILE,
        locations.ZED_RULES_FILE,
        locations.CLINE_RULES_FILE,
        locations.CLINE_RULES_TREE,
        locations.WINDSURF_RULES_TREE,
        locations.KIRO_STEERING_TREE,
        locations.COPILOT_PROMPTS_TREE,
        locations.COPILOT_CHATMODES_TREE,
        locations.COPILOT_AGENTS_TREE,
        locations.QODO_FILE,
        locations.QODO_TREE,
        locations.CURSOR_RULES_FILE,
        locations.WINDSURF_RULES_FILE,
        locations.CLAUDE_RULES_TREE,
        locations.CLAUDE_SKILLS_TREE,
        locations.CLAUDE_COMMANDS_TREE,
        locations.CLAUDE_AGENTS_TREE,
        locations.AGENTS_TREE,
        locations.CURSOR_RULES_TREE,
        locations.PI_TREE,
        locations.ROOT_RULES_TREE,
        locations.LINT_RULES_TREE,
        locations.AST_GREP_TREE,
        locations.SEMGREP_TREE,
        locations.SEMGREP_FILE,
        locations.AST_GREP_FILE,
        locations.COPILOT_INSTRUCTIONS_FILE,
        locations.COPILOT_INSTRUCTIONS_TREE,
        locations.ESLINT_FILE,
        locations.BIOME_FILE,
        locations.OXLINT_FILE,
        locations.RUFF_FILE,
        locations.PRETTIER_FILE,
        locations.TYPESCRIPT_FILE,
        locations.DEPENDENCY_CRUISER_FILE,
        locations.IMPORT_LINTER_FILE,
        locations.CODERABBIT_FILE,
        locations.GREPTILE_FILE,
        locations.GREPTILE_TREE,
        locations.BUGBOT_FILE,
        locations.GEMINI_STYLEGUIDE_FILE,
        locations.GEMINI_CONFIGURATION_FILE,
        locations.SOURCERY_FILE,
        locations.PULL_REQUEST_TEMPLATE_FILE,
        locations.PULL_REQUEST_TEMPLATE_TREE,
        locations.MEMORY_FILE,
        *configs.STANDARD_FILES,
    ),
}

TIER_PRECEDENCE = (RiskTier.REPORT_ONLY, RiskTier.SENSITIVE, RiskTier.STANDARD)
