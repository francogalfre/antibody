import pytest

from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.check import check_path
from antibody.harness.allowlist.enums import PathDenialReason

STANDARD_CONFIGURATIONS = [
    ".golangci.yml",
    ".golangci.yaml",
    ".golangci.toml",
    ".golangci.json",
    "services/api/.golangci.yml",
    "staticcheck.conf",
    "clippy.toml",
    ".clippy.toml",
    "rustfmt.toml",
    ".rustfmt.toml",
    "crates/core/rustfmt.toml",
    "deny.toml",
    "checkstyle.xml",
    "config/checkstyle/checkstyle.xml",
    "config/checkstyle/checkstyle-suppressions.xml",
    "pmd-ruleset.xml",
    "config/pmd/ruleset.xml",
    "spotbugs-exclude.xml",
    "config/detekt/detekt.yml",
    "detekt.yaml",
    ".editorconfig",
    "src/.editorconfig",
    ".rubocop.yml",
    ".rubocop_todo.yml",
    "sorbet/config",
    "packwerk.yml",
    "packs/billing/package.yml",
    "phpstan.neon",
    "phpstan.neon.dist",
    "psalm.xml",
    "psalm.xml.dist",
    "deptrac.yaml",
    "deptrac.yml",
    ".php-cs-fixer.php",
    ".php-cs-fixer.dist.php",
    "Directory.Build.props",
    "src/Directory.Build.props",
    ".swiftlint.yml",
    "analysis_options.yaml",
    "packages/app/analysis_options.yaml",
    ".credo.exs",
    ".shellcheckrc",
    ".tflint.hcl",
    ".sqlfluff",
    ".hadolint.yaml",
    ".hadolint.yml",
    ".semgrep.yml",
    ".semgrep/rules/injection.yaml",
    "sgconfig.yml",
    ".ast-grep/rules/no-todo.yml",
    "rules/no-eval.yml",
    ".dependency-cruiser.cjs",
]

SENSITIVE_CONFIGURATIONS = [
    ".pre-commit-config.yaml",
]

NEVER_MANIFESTS = [
    ("go.mod", PathDenialReason.FORBIDDEN_MANIFEST),
    ("go.work", PathDenialReason.FORBIDDEN_MANIFEST),
    ("go.sum", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("Cargo.toml", PathDenialReason.FORBIDDEN_MANIFEST),
    ("crates/core/Cargo.toml", PathDenialReason.FORBIDDEN_MANIFEST),
    ("Cargo.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("pom.xml", PathDenialReason.FORBIDDEN_MANIFEST),
    ("build.gradle", PathDenialReason.FORBIDDEN_MANIFEST),
    ("build.gradle.kts", PathDenialReason.FORBIDDEN_MANIFEST),
    ("settings.gradle.kts", PathDenialReason.FORBIDDEN_MANIFEST),
    ("gradle.lockfile", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("Gemfile", PathDenialReason.FORBIDDEN_MANIFEST),
    ("Gemfile.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("app.gemspec", PathDenialReason.FORBIDDEN_MANIFEST),
    ("composer.json", PathDenialReason.FORBIDDEN_MANIFEST),
    ("composer.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("src/App/App.csproj", PathDenialReason.FORBIDDEN_MANIFEST),
    ("App.fsproj", PathDenialReason.FORBIDDEN_MANIFEST),
    ("Directory.Packages.props", PathDenialReason.FORBIDDEN_MANIFEST),
    ("packages.lock.json", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("Package.swift", PathDenialReason.FORBIDDEN_MANIFEST),
    ("Package.resolved", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("pubspec.yaml", PathDenialReason.FORBIDDEN_MANIFEST),
    ("pubspec.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("mix.exs", PathDenialReason.FORBIDDEN_MANIFEST),
    ("mix.lock", PathDenialReason.FORBIDDEN_LOCKFILE),
    (".terraform.lock.hcl", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("global.json", PathDenialReason.NOT_WRITABLE),
    ("nx.json", PathDenialReason.NOT_WRITABLE),
    ("phpstan-baseline.neon", PathDenialReason.NOT_WRITABLE),
]

NEVER_SOURCE_CODE = [
    "main.go",
    "src/lib.rs",
    "src/Main.java",
    "src/main.kt",
    "build.kts",
    "app/models/user.rb",
    "src/Controller.php",
    "src/Program.cs",
    "Sources/App/main.swift",
    "lib/main.dart",
    "lib/app.ex",
    "test/app_test.exs",
    "infra/main.tf",
    "db/migrate/001.sql",
]

CASE_TRICKS = [
    ("CARGO.TOML", PathDenialReason.FORBIDDEN_MANIFEST),
    ("GO.MOD", PathDenialReason.FORBIDDEN_MANIFEST),
    ("App.CSPROJ", PathDenialReason.FORBIDDEN_MANIFEST),
    ("MIX.EXS", PathDenialReason.FORBIDDEN_MANIFEST),
    ("PUBSPEC.LOCK", PathDenialReason.FORBIDDEN_LOCKFILE),
    ("Main.GO", PathDenialReason.FORBIDDEN_SOURCE_CODE),
]


@pytest.mark.parametrize("path", STANDARD_CONFIGURATIONS)
def test_language_configurations_are_standard(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.STANDARD
    assert verdict.is_writable
    assert verdict.reason is None


@pytest.mark.parametrize("path", SENSITIVE_CONFIGURATIONS)
def test_configurations_that_execute_code_are_sensitive(path: str) -> None:
    assert check_path(path).tier == RiskTier.SENSITIVE


@pytest.mark.parametrize(("path", "reason"), NEVER_MANIFESTS + CASE_TRICKS)
def test_manifests_and_lockfiles_of_every_language_are_never(
    path: str, reason: PathDenialReason
) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.NEVER
    assert verdict.reason == reason


@pytest.mark.parametrize("path", NEVER_SOURCE_CODE)
def test_source_code_of_every_language_is_never(path: str) -> None:
    verdict = check_path(path)

    assert verdict.tier == RiskTier.NEVER
    assert verdict.reason in (
        PathDenialReason.FORBIDDEN_SOURCE_CODE,
        PathDenialReason.FORBIDDEN_TEST,
    )


def test_php_cs_fixer_configuration_is_not_mistaken_for_source_code() -> None:
    assert check_path(".php-cs-fixer.dist.php").reason is None
    assert check_path("src/fixer.php").reason == PathDenialReason.FORBIDDEN_SOURCE_CODE
