from collections.abc import Callable
from pathlib import Path

import pytest

from antibody.contracts.audit.schema import AuditCheck, HarnessAudit
from antibody.harness.audit import rules
from antibody.harness.audit.build import build_harness_audit
from antibody.harness.audit.schema import AuditInput
from antibody.harness.detect.tools import detect_tools
from antibody.harness.inventory.scan import scan_harness_files

WriteRepository = Callable[[dict[str, str]], Path]

GO_MODULE = {"go.mod": "module example.com/x\n\ngo 1.23\n"}
RUST_PACKAGE = {"Cargo.toml": "[package]\nname = 'x'\n"}
KOTLIN_PROJECT = {"build.gradle.kts": 'plugins { kotlin("jvm") }\n'}
TYPESCRIPT_PROJECT = {"package.json": "{}", "tsconfig.json": '{"compilerOptions": {}}'}


def audit_checkout(checkout_directory: Path) -> HarnessAudit:
    return build_harness_audit(
        AuditInput(
            repository="owner/name",
            checkout_directory=checkout_directory,
            harness_files=scan_harness_files(checkout_directory),
            detected_tools=detect_tools(checkout_directory),
        )
    )


def find_check(audit: HarnessAudit, rule_id: str) -> AuditCheck:
    return next(check for check in audit.checks if check.id == rule_id)


def test_a_go_repository_without_golangci_fails_the_linter_rule(
    write_repository: WriteRepository,
) -> None:
    check = find_check(audit_checkout(write_repository(GO_MODULE)), rules.LINTER_CONFIGURED.id)

    assert not check.is_passing
    assert "golangci_lint" in check.detail


def test_a_go_repository_with_golangci_passes_the_linter_rule(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({**GO_MODULE, ".golangci.yml": "version: 2\n"})

    check = find_check(audit_checkout(root), rules.LINTER_CONFIGURED.id)

    assert check.is_passing
    assert check.evidence_paths == (".golangci.yml",)


def test_go_gets_its_formatter_test_runner_and_strictness_from_the_toolchain(
    write_repository: WriteRepository,
) -> None:
    audit = audit_checkout(write_repository(GO_MODULE))

    for rule in (rules.FORMATTER_CONFIGURED, rules.TEST_RUNNER_CONFIGURED, rules.STRICT_TYPES):
        assert find_check(audit, rule.id).is_passing


def test_a_rust_repository_without_clippy_lints_fails_the_linter_rule(
    write_repository: WriteRepository,
) -> None:
    check = find_check(audit_checkout(write_repository(RUST_PACKAGE)), rules.LINTER_CONFIGURED.id)

    assert not check.is_passing
    assert "clippy" in check.detail


def test_a_cargo_lints_table_counts_as_clippy_configuration(
    write_repository: WriteRepository,
) -> None:
    root = write_repository(
        {"Cargo.toml": "[package]\nname = 'x'\n\n[lints.clippy]\nall = 'warn'\n"}
    )

    check = find_check(audit_checkout(root), rules.LINTER_CONFIGURED.id)

    assert check.is_passing
    assert check.evidence_paths == ("Cargo.toml",)


def test_cargo_deny_bans_count_as_a_boundary(write_repository: WriteRepository) -> None:
    root = write_repository({**RUST_PACKAGE, "deny.toml": "[bans]\nmultiple-versions = 'deny'\n"})

    assert find_check(audit_checkout(root), rules.ENFORCED_BOUNDARIES.id).is_passing


def test_cargo_deny_without_bans_is_not_a_boundary(write_repository: WriteRepository) -> None:
    root = write_repository({**RUST_PACKAGE, "deny.toml": "[licenses]\nallow = []\n"})

    assert not find_check(audit_checkout(root), rules.ENFORCED_BOUNDARIES.id).is_passing


def test_golangci_depguard_counts_as_a_boundary(write_repository: WriteRepository) -> None:
    root = write_repository({**GO_MODULE, ".golangci.yml": "linters:\n  enable:\n    - depguard\n"})

    check = find_check(audit_checkout(root), rules.ENFORCED_BOUNDARIES.id)

    assert check.is_passing
    assert check.evidence_paths == (".golangci.yml",)


def test_a_kotlin_repository_without_detekt_fails_the_linter_rule(
    write_repository: WriteRepository,
) -> None:
    check = find_check(audit_checkout(write_repository(KOTLIN_PROJECT)), rules.LINTER_CONFIGURED.id)

    assert not check.is_passing
    assert "detekt" in check.detail


def test_a_kotlin_repository_with_detekt_passes_the_linter_rule(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({**KOTLIN_PROJECT, "config/detekt/detekt.yml": "build: {}\n"})

    assert find_check(audit_checkout(root), rules.LINTER_CONFIGURED.id).is_passing


def test_archunit_dependency_counts_as_a_boundary(write_repository: WriteRepository) -> None:
    root = write_repository({"pom.xml": "<artifactId>archunit-junit5</artifactId>"})

    check = find_check(audit_checkout(root), rules.ENFORCED_BOUNDARIES.id)

    assert check.is_passing
    assert check.evidence_paths == ("pom.xml",)


def test_a_typescript_repository_without_strict_fails(write_repository: WriteRepository) -> None:
    check = find_check(audit_checkout(write_repository(TYPESCRIPT_PROJECT)), rules.STRICT_TYPES.id)

    assert not check.is_passing
    assert "typescript" in check.detail


@pytest.mark.parametrize(
    ("files", "is_strict"),
    [
        ({"composer.json": "{}", "phpstan.neon": "parameters:\n  level: 8\n"}, True),
        ({"composer.json": "{}", "phpstan.neon": "parameters:\n  level: max\n"}, True),
        ({"composer.json": "{}", "phpstan.neon": "parameters:\n  level: 3\n"}, False),
        ({"composer.json": "{}", "psalm.xml": '<psalm errorLevel="2"/>'}, True),
        ({"composer.json": "{}", "psalm.xml": '<psalm errorLevel="6"/>'}, False),
        ({"composer.json": "{}"}, False),
        (
            {
                "pubspec.yaml": "name: x",
                "analysis_options.yaml": "analyzer:\n  strict-casts: true\n",
            },
            True,
        ),
        ({"pubspec.yaml": "name: x", "analysis_options.yaml": "include: x\n"}, False),
        ({"App.csproj": "<Nullable>enable</Nullable>"}, True),
        ({"App.csproj": "<TreatWarningsAsErrors>true</TreatWarningsAsErrors>"}, True),
        ({"Directory.Build.props": "<Nullable>enable</Nullable>"}, True),
        ({"App.csproj": "<Project></Project>"}, False),
    ],
)
def test_strictness_is_read_for_php_dart_and_csharp(
    write_repository: WriteRepository, files: dict[str, str], *, is_strict: bool
) -> None:
    root = write_repository(files)

    assert find_check(audit_checkout(root), rules.STRICT_TYPES.id).is_passing == is_strict


@pytest.mark.parametrize(
    "files",
    [
        {"mix.exs": "x", ".credo.exs": "x"},
        {"Gemfile": "gem 'rubocop'"},
        {"Package.swift": "x", ".swiftlint.yml": "x"},
        {"pubspec.yaml": "x", "analysis_options.yaml": "x"},
        {"composer.json": "{}", "phpstan.neon": "x"},
        {"App.csproj": "<PackageReference Include='Roslynator.Analyzers' />"},
        {"pom.xml": "checkstyle"},
    ],
)
def test_each_language_has_a_linter_that_satisfies_the_rule(
    write_repository: WriteRepository, files: dict[str, str]
) -> None:
    assert find_check(
        audit_checkout(write_repository(files)), rules.LINTER_CONFIGURED.id
    ).is_passing


def test_shell_and_docker_linters_do_not_stand_in_for_a_language_linter(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({**GO_MODULE, ".shellcheckrc": "", ".hadolint.yaml": ""})

    assert not find_check(audit_checkout(root), rules.LINTER_CONFIGURED.id).is_passing


def test_an_editorconfig_alone_is_not_a_formatter(write_repository: WriteRepository) -> None:
    root = write_repository({"Gemfile": "gem 'rails'", ".editorconfig": "root = true\n"})

    assert not find_check(audit_checkout(root), rules.FORMATTER_CONFIGURED.id).is_passing


@pytest.mark.parametrize(
    ("files", "rule_id"),
    [
        ({"pom.xml": "junit"}, rules.TEST_RUNNER_CONFIGURED.id),
        ({"Gemfile": "gem 'rspec'"}, rules.TEST_RUNNER_CONFIGURED.id),
        ({"composer.json": "{}", "phpunit.xml": "x"}, rules.TEST_RUNNER_CONFIGURED.id),
        ({"build.gradle.kts": "ktlint"}, rules.FORMATTER_CONFIGURED.id),
        ({"composer.json": "{}", ".php-cs-fixer.php": "x"}, rules.FORMATTER_CONFIGURED.id),
        ({"pyproject.toml": "[tool.black]\n"}, rules.FORMATTER_CONFIGURED.id),
        ({"Cargo.toml": "x", "rustfmt.toml": "x"}, rules.FORMATTER_CONFIGURED.id),
    ],
)
def test_runners_and_formatters_of_each_language_satisfy_their_rules(
    write_repository: WriteRepository, files: dict[str, str], rule_id: str
) -> None:
    assert find_check(audit_checkout(write_repository(files)), rule_id).is_passing


def test_java_has_no_formatter_tool_so_the_formatter_rule_fails(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({"pom.xml": "<project/>"})

    check = find_check(audit_checkout(root), rules.FORMATTER_CONFIGURED.id)

    assert not check.is_passing


@pytest.mark.parametrize(
    "files",
    [
        {".semgrep.yml": "rules: []\n"},
        {".semgrep/rules/a.yaml": "rules: []\n"},
        {"sgconfig.yml": "ruleDirs: []\n"},
        {".ast-grep/rules/a.yml": "id: a\n"},
    ],
)
def test_a_structural_rule_engine_satisfies_the_structural_rule(
    write_repository: WriteRepository, files: dict[str, str]
) -> None:
    check = find_check(
        audit_checkout(write_repository(files)), rules.STRUCTURAL_RULES_CONFIGURED.id
    )

    assert check.is_passing


def test_a_repository_without_a_structural_engine_fails_the_structural_rule(
    write_repository: WriteRepository,
) -> None:
    root = write_repository({**GO_MODULE, ".golangci.yml": "version: 2\n"})

    check = find_check(audit_checkout(root), rules.STRUCTURAL_RULES_CONFIGURED.id)

    assert not check.is_passing
    assert "Semgrep" in check.detail
