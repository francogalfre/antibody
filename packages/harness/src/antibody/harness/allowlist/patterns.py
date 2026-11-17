from antibody.harness.allowlist.enums import PathDenialReason

ANYWHERE = r"(?:.*/)?"
HARNESS_TEXT_EXTENSIONS = r"(?:md|mdc|ya?ml)"
HARNESS_TREES = r"(?:\.agents|\.claude/skills|\.claude/rules|\.cursor/rules)"
SOURCE_EXTENSIONS = (
    "py|pyi|js|jsx|mjs|cjs|ts|tsx|go|rs|java|kt|rb|php|c|cc|cpp|h|hpp|cs|swift"
    "|sh|bash|zsh|ps1|bat|cmd|vue|svelte"
)

FORBIDDEN_PATTERNS: dict[PathDenialReason, tuple[str, ...]] = {
    PathDenialReason.FORBIDDEN_WORKFLOW: (ANYWHERE + r"\.github/workflows(?:/.*)?",),
    PathDenialReason.FORBIDDEN_HOOK: (
        ANYWHERE + r"\.git(?:/.*)?",
        ANYWHERE + r"\.husky(?:/.*)?",
        ANYWHERE + r"\.githooks(?:/.*)?",
        ANYWHERE + r"\.?lefthook(?:-local)?\.(?:ya?ml|json|toml)",
    ),
    PathDenialReason.FORBIDDEN_LOCKFILE: (
        ANYWHERE + r"[^/]*\.lock",
        ANYWHERE + r"bun\.lockb",
        ANYWHERE + r"package-lock\.json",
        ANYWHERE + r"npm-shrinkwrap\.json",
        ANYWHERE + r"pnpm-lock\.yaml",
        ANYWHERE + r"go\.(?:work\.)?sum",
        ANYWHERE + r"packages\.lock\.json",
    ),
    PathDenialReason.FORBIDDEN_MANIFEST: (
        ANYWHERE + r"package\.json",
        ANYWHERE + r"pyproject\.toml",
        ANYWHERE + r"requirements[^/]*\.txt",
        ANYWHERE + r"go\.mod",
        ANYWHERE + r"cargo\.toml",
        ANYWHERE + r"pipfile",
        ANYWHERE + r"setup\.(?:py|cfg)",
        ANYWHERE + r"gemfile",
        ANYWHERE + r"composer\.json",
        ANYWHERE + r"pom\.xml",
        ANYWHERE + r"build\.gradle(?:\.kts)?",
        ANYWHERE + r"deno\.json",
    ),
    PathDenialReason.FORBIDDEN_CREDENTIAL: (
        ANYWHERE + r"\.env(?:\..*)?",
        ANYWHERE + r"\.envrc",
        r".*\.(?:pem|key|p12|pfx|jks|keystore)",
        ANYWHERE + r"secrets?/.*",
        ANYWHERE + r"id_(?:rsa|dsa|ecdsa|ed25519)(?:\.pub)?",
        ANYWHERE + r"\.(?:npmrc|pypirc|netrc)",
    ),
    PathDenialReason.FORBIDDEN_MCP_CONFIGURATION: (
        ANYWHERE + r"\.?mcp\.json",
        ANYWHERE + r"\.claude/settings[^/]*\.json",
    ),
    PathDenialReason.FORBIDDEN_ANTIBODY_PRIVATE: (
        ANYWHERE + r"\.antibody/(?:config\.ya?ml|state\.json)",
    ),
    PathDenialReason.FORBIDDEN_SOURCE_CODE: (r".*\.(?:" + SOURCE_EXTENSIONS + ")",),
    PathDenialReason.FORBIDDEN_TEST: (
        ANYWHERE + r"(?:tests?|__tests__|specs?)/.*",
        r".*\.(?:test|spec)\.[^/]+",
        ANYWHERE + r"test_[^/]*",
        ANYWHERE + r"[^/]*_test\.[^/]+",
    ),
    PathDenialReason.FORBIDDEN_VENDORED: (
        ANYWHERE + r"(?:node_modules|vendor|\.venv|venv|dist|build)(?:/.*)?",
    ),
    PathDenialReason.FORBIDDEN_HARNESS_EXECUTABLE: (
        HARNESS_TREES + r"/(?:.*/)?(?:hooks|scripts|bin|mcp)(?:/.*)?",
    ),
    PathDenialReason.FORBIDDEN_HOOK_CONFIGURATION: (
        ANYWHERE + r"[^/]*hooks\.json",
        ANYWHERE + r"\.claude/hooks(?:/.*)?",
    ),
}

WRITABLE_PATTERNS: tuple[str, ...] = (
    ANYWHERE + r"AGENTS\.md",
    ANYWHERE + r"CLAUDE\.md",
    ANYWHERE + r"GEMINI\.md",
    ANYWHERE + r"CONVENTIONS\.md",
    r"\.cursorrules",
    r"\.windsurfrules",
    r"\.claude/rules/(?:.+/)?[^/]+\." + HARNESS_TEXT_EXTENSIONS,
    r"\.claude/skills/(?:.+/)?[^/]+\." + HARNESS_TEXT_EXTENSIONS,
    r"\.agents/(?:.+/)?[^/]+\." + HARNESS_TEXT_EXTENSIONS,
    r"\.cursor/rules/(?:.+/)?[^/]+\." + HARNESS_TEXT_EXTENSIONS,
    r"\.github/copilot-instructions\.md",
    r"\.github/instructions/[^/]+\.instructions\.md",
    r"\.coderabbit\.ya?ml",
    r"greptile\.json",
    r"\.greptile/.+",
    r"\.gemini/styleguide\.md",
    r"\.gemini/config\.ya?ml",
    r"\.sourcery\.ya?ml",
    r"\.antibody/memory\.md",
)
