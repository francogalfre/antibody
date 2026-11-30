from antibody.harness.allowlist.locations import ANYWHERE

GOLANGCI_FILE = ANYWHERE + r"\.golangci\.(?:ya?ml|toml|json)"
STATICCHECK_FILE = ANYWHERE + r"staticcheck\.conf"
CLIPPY_FILE = ANYWHERE + r"\.?clippy\.toml"
RUSTFMT_FILE = ANYWHERE + r"\.?rustfmt\.toml"
CARGO_DENY_FILE = ANYWHERE + r"deny\.toml"
CHECKSTYLE_FILE = ANYWHERE + r"checkstyle[^/]*\.xml"
PMD_FILE = ANYWHERE + r"(?:pmd[^/]*|ruleset)\.xml"
SPOTBUGS_FILE = ANYWHERE + r"(?:spotbugs|findbugs)[^/]*\.xml"
DETEKT_FILE = ANYWHERE + r"detekt[^/]*\.ya?ml"
RUBOCOP_FILE = ANYWHERE + r"\.rubocop[^/]*\.yml"
SORBET_FILE = ANYWHERE + r"sorbet/config"
PACKWERK_FILE = ANYWHERE + r"(?:packwerk|package)\.yml"
PHPSTAN_FILE = ANYWHERE + r"phpstan\.neon(?:\.dist)?"
PSALM_FILE = ANYWHERE + r"psalm\.xml(?:\.dist)?"
DEPTRAC_FILE = ANYWHERE + r"deptrac[^/]*\.ya?ml"
PHP_CS_FIXER_FILE = ANYWHERE + r"\.php-cs-fixer(?:\.dist)?\.php"
DIRECTORY_BUILD_FILE = ANYWHERE + r"Directory\.Build\.props"
SWIFTLINT_FILE = ANYWHERE + r"\.swiftlint\.ya?ml"
DART_ANALYSIS_FILE = ANYWHERE + r"analysis_options\.ya?ml"
CREDO_FILE = ANYWHERE + r"\.credo\.exs"
SHELLCHECK_FILE = ANYWHERE + r"\.shellcheckrc"
TFLINT_FILE = ANYWHERE + r"\.tflint\.hcl"
SQLFLUFF_FILE = ANYWHERE + r"\.sqlfluff"
HADOLINT_FILE = ANYWHERE + r"\.hadolint\.ya?ml"
EDITORCONFIG_FILE = ANYWHERE + r"\.editorconfig"

LINT_FILES = (
    GOLANGCI_FILE,
    STATICCHECK_FILE,
    CLIPPY_FILE,
    CARGO_DENY_FILE,
    CHECKSTYLE_FILE,
    PMD_FILE,
    SPOTBUGS_FILE,
    DETEKT_FILE,
    RUBOCOP_FILE,
    DIRECTORY_BUILD_FILE,
    SWIFTLINT_FILE,
    CREDO_FILE,
    SHELLCHECK_FILE,
    TFLINT_FILE,
    SQLFLUFF_FILE,
    HADOLINT_FILE,
)

FORMAT_FILES = (RUSTFMT_FILE, PHP_CS_FIXER_FILE, EDITORCONFIG_FILE)

TYPE_FILES = (SORBET_FILE, PHPSTAN_FILE, PSALM_FILE, DART_ANALYSIS_FILE)

BOUNDARY_FILES = (PACKWERK_FILE, DEPTRAC_FILE)

STANDARD_FILES = LINT_FILES + FORMAT_FILES + TYPE_FILES + BOUNDARY_FILES
