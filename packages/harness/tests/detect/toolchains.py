from collections.abc import Callable
from pathlib import Path

import pytest

from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.detect.tools import detect_tools

WriteRepository = Callable[[dict[str, str]], Path]

MARKER_CASES = [
    (".golangci.yml", ToolName.GOLANGCI_LINT, ToolCategory.LINTER),
    (".golangci.toml", ToolName.GOLANGCI_LINT, ToolCategory.LINTER),
    ("staticcheck.conf", ToolName.STATICCHECK, ToolCategory.LINTER),
    ("go.mod", ToolName.GO_TEST, ToolCategory.TEST_RUNNER),
    ("clippy.toml", ToolName.CLIPPY, ToolCategory.LINTER),
    (".clippy.toml", ToolName.CLIPPY, ToolCategory.LINTER),
    ("rustfmt.toml", ToolName.RUSTFMT, ToolCategory.FORMATTER),
    (".rustfmt.toml", ToolName.RUSTFMT, ToolCategory.FORMATTER),
    ("deny.toml", ToolName.CARGO_DENY, ToolCategory.SECURITY_SCANNER),
    ("Cargo.toml", ToolName.CARGO_TEST, ToolCategory.TEST_RUNNER),
    ("config/checkstyle/checkstyle.xml", ToolName.CHECKSTYLE, ToolCategory.LINTER),
    ("config/pmd/pmd-ruleset.xml", ToolName.PMD, ToolCategory.LINTER),
    ("config/spotbugs-exclude.xml", ToolName.SPOTBUGS, ToolCategory.LINTER),
    ("config/detekt/detekt.yml", ToolName.DETEKT, ToolCategory.LINTER),
    (".rubocop.yml", ToolName.RUBOCOP, ToolCategory.LINTER),
    ("sorbet/config", ToolName.SORBET, ToolCategory.TYPE_CHECKER),
    ("packwerk.yml", ToolName.PACKWERK, ToolCategory.BOUNDARY_CHECKER),
    ("packs/a/package.yml", ToolName.PACKWERK, ToolCategory.BOUNDARY_CHECKER),
    (".rspec", ToolName.RSPEC, ToolCategory.TEST_RUNNER),
    ("phpstan.neon.dist", ToolName.PHPSTAN, ToolCategory.LINTER),
    ("psalm.xml", ToolName.PSALM, ToolCategory.LINTER),
    ("deptrac.yaml", ToolName.DEPTRAC, ToolCategory.BOUNDARY_CHECKER),
    (".php-cs-fixer.dist.php", ToolName.PHP_CS_FIXER, ToolCategory.FORMATTER),
    ("phpunit.xml.dist", ToolName.PHPUNIT, ToolCategory.TEST_RUNNER),
    (".swiftlint.yml", ToolName.SWIFTLINT, ToolCategory.LINTER),
    ("analysis_options.yaml", ToolName.DART_ANALYZER, ToolCategory.LINTER),
    (".credo.exs", ToolName.CREDO, ToolCategory.LINTER),
    (".shellcheckrc", ToolName.SHELLCHECK, ToolCategory.LINTER),
    (".tflint.hcl", ToolName.TFLINT, ToolCategory.LINTER),
    (".sqlfluff", ToolName.SQLFLUFF, ToolCategory.LINTER),
    (".hadolint.yaml", ToolName.HADOLINT, ToolCategory.LINTER),
    (".semgrep.yml", ToolName.SEMGREP, ToolCategory.STRUCTURAL_SEARCH),
    (".semgrep/rules/a.yaml", ToolName.SEMGREP, ToolCategory.STRUCTURAL_SEARCH),
    ("sgconfig.yml", ToolName.AST_GREP, ToolCategory.STRUCTURAL_SEARCH),
    (".pre-commit-config.yaml", ToolName.PRE_COMMIT, ToolCategory.GIT_HOOKS),
    (".editorconfig", ToolName.EDITORCONFIG, ToolCategory.FORMATTER),
    (".dependency-cruiser.cjs", ToolName.DEPENDENCY_CRUISER, ToolCategory.BOUNDARY_CHECKER),
    ("nx.json", ToolName.NX, ToolCategory.BOUNDARY_CHECKER),
    (".importlinter", ToolName.IMPORT_LINTER, ToolCategory.BOUNDARY_CHECKER),
    ("GEMINI.md", ToolName.GEMINI_CLI, ToolCategory.CODING_AGENT),
    (".gemini/settings.json", ToolName.GEMINI_CLI, ToolCategory.CODING_AGENT),
    (".windsurf/rules/a.md", ToolName.WINDSURF, ToolCategory.CODING_AGENT),
    (".windsurfrules", ToolName.WINDSURF, ToolCategory.CODING_AGENT),
    (".clinerules", ToolName.CLINE, ToolCategory.CODING_AGENT),
    (".clinerules/a.md", ToolName.CLINE, ToolCategory.CODING_AGENT),
    (".kiro/steering/a.md", ToolName.KIRO, ToolCategory.CODING_AGENT),
    (".rules", ToolName.ZED, ToolCategory.CODING_AGENT),
    ("CONVENTIONS.md", ToolName.AIDER, ToolCategory.CODING_AGENT),
    (".pr_agent.toml", ToolName.QODO, ToolCategory.REVIEWER),
    (".qodo/a.md", ToolName.QODO, ToolCategory.REVIEWER),
    (".sourcery.yaml", ToolName.SOURCERY, ToolCategory.REVIEWER),
    (".github/prompts/a.prompt.md", ToolName.COPILOT, ToolCategory.REVIEWER),
    (".github/chatmodes/a.chatmode.md", ToolName.COPILOT, ToolCategory.REVIEWER),
    (".github/agents/a.agent.md", ToolName.COPILOT, ToolCategory.REVIEWER),
]

HINT_CASES = [
    ("pom.xml", "<artifactId>checkstyle</artifactId>", ToolName.CHECKSTYLE),
    ("pom.xml", "<artifactId>spotbugs-maven-plugin</artifactId>", ToolName.SPOTBUGS),
    ("pom.xml", "<artifactId>maven-pmd-plugin</artifactId>", ToolName.PMD),
    ("pom.xml", "<artifactId>archunit-junit5</artifactId>", ToolName.ARCHUNIT),
    ("pom.xml", "<artifactId>junit-jupiter</artifactId>", ToolName.JUNIT),
    ("build.gradle.kts", 'id("io.gitlab.arturbosch.detekt")', ToolName.DETEKT),
    ("build.gradle.kts", 'id("org.jlleitschuh.gradle.ktlint")', ToolName.KTLINT),
    ("Gemfile", "gem 'rubocop'", ToolName.RUBOCOP),
    ("Gemfile", "gem 'sorbet'", ToolName.SORBET),
    ("Gemfile", "gem 'packwerk'", ToolName.PACKWERK),
    ("Gemfile", "gem 'rspec-rails'", ToolName.RSPEC),
    ("composer.json", '{"require-dev": {"phpstan/phpstan": "1"}}', ToolName.PHPSTAN),
    ("composer.json", '{"require-dev": {"vimeo/psalm": "5"}}', ToolName.PSALM),
    ("composer.json", '{"require-dev": {"qossmic/deptrac": "2"}}', ToolName.DEPTRAC),
    ("composer.json", '{"require-dev": {"phpunit/phpunit": "11"}}', ToolName.PHPUNIT),
    ("composer.json", '{"require-dev": {"friendsofphp/php-cs-fixer": "3"}}', ToolName.PHP_CS_FIXER),
    ("App.csproj", '<PackageReference Include="StyleCop.Analyzers" />', ToolName.DOTNET_ANALYZERS),
    ("Directory.Build.props", "<AnalysisLevel>latest</AnalysisLevel>", ToolName.DOTNET_ANALYZERS),
    ("Package.swift", '.package(url: "https://x/SwiftLint")', ToolName.SWIFTLINT),
    ("mix.exs", "{:credo, '~> 1.7'}", ToolName.CREDO),
    ("Cargo.toml", "[lints.clippy]\npedantic = 'warn'\n", ToolName.CLIPPY),
    ("Cargo.toml", "[workspace.lints.rust]\nunsafe_code = 'forbid'\n", ToolName.CLIPPY),
    (".golangci.yml", "linters:\n  enable:\n    - govet\n", ToolName.GO_VET),
    (".golangci.yml", "linters:\n  enable:\n    - gofumpt\n", ToolName.GOFMT),
    (".golangci.yml", "linters:\n  enable:\n    - staticcheck\n", ToolName.STATICCHECK),
    ("pyproject.toml", "[tool.black]\nline-length = 100\n", ToolName.BLACK),
    ("pyproject.toml", "[tool.isort]\nprofile = 'black'\n", ToolName.ISORT),
    ("pyproject.toml", "[tool.importlinter]\nroot_package = 'x'\n", ToolName.IMPORT_LINTER),
    (".pre-commit-config.yaml", "repos:\n  - repo: https://x/semgrep\n", ToolName.SEMGREP),
    ("package.json", '{"devDependencies": {"nx": "20"}}', ToolName.NX),
    (
        "package.json",
        '{"devDependencies": {"eslint-plugin-boundaries": "5"}}',
        ToolName.ESLINT_PLUGIN_BOUNDARIES,
    ),
    (
        "package.json",
        '{"devDependencies": {"dependency-cruiser": "16"}}',
        ToolName.DEPENDENCY_CRUISER,
    ),
    ("pyproject.toml", '[project]\nname = "x"\ndependencies = ["black"]\n', ToolName.BLACK),
]

NEGATIVE_HINT_CASES = [
    ("Cargo.toml", "[package]\nname = 'x'\n", ToolName.CLIPPY),
    ("pom.xml", "<project></project>", ToolName.CHECKSTYLE),
    ("Gemfile", "gem 'rails'", ToolName.RUBOCOP),
    ("composer.json", '{"require": {}}', ToolName.PHPSTAN),
    ("README.md", "checkstyle rubocop phpstan", ToolName.RUBOCOP),
]


@pytest.mark.parametrize(("path", "name", "category"), MARKER_CASES)
def test_marker_file_detects_its_tool(
    write_repository: WriteRepository, path: str, name: ToolName, category: ToolCategory
) -> None:
    root = write_repository({path: "x"})

    tools = {tool.name: tool for tool in detect_tools(root)}

    assert tools[name].category == category
    assert tools[name].evidence_path == path


@pytest.mark.parametrize(("path", "text", "name"), HINT_CASES)
def test_manifest_text_detects_the_tool_it_names(
    write_repository: WriteRepository, path: str, text: str, name: ToolName
) -> None:
    root = write_repository({path: text})

    tools = {tool.name: tool.evidence_path for tool in detect_tools(root)}

    assert tools[name] == path


@pytest.mark.parametrize(("path", "text", "name"), NEGATIVE_HINT_CASES)
def test_manifest_text_without_the_tool_does_not_detect_it(
    write_repository: WriteRepository, path: str, text: str, name: ToolName
) -> None:
    root = write_repository({path: text})

    assert name not in {tool.name for tool in detect_tools(root)}


def test_a_symlinked_manifest_is_not_read(tmp_path: Path) -> None:
    (tmp_path / "real.toml").write_text("[lints.clippy]\n")
    (tmp_path / "Cargo.toml").symlink_to(tmp_path / "real.toml")

    assert ToolName.CLIPPY not in {tool.name for tool in detect_tools(tmp_path)}


def test_an_oversized_manifest_is_not_read(write_repository: WriteRepository) -> None:
    root = write_repository({"Cargo.toml": "# filler\n" * 40_000 + "[lints.clippy]\n"})

    assert ToolName.CLIPPY not in {tool.name for tool in detect_tools(root)}


def test_a_marker_wins_over_a_hint_as_evidence(write_repository: WriteRepository) -> None:
    root = write_repository({"clippy.toml": "", "Cargo.toml": "[lints.clippy]\n"})

    tools = {tool.name: tool.evidence_path for tool in detect_tools(root)}

    assert tools[ToolName.CLIPPY] == "clippy.toml"
