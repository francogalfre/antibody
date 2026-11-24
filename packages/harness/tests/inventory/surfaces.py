import pytest

from antibody.contracts.harness.enums import HarnessFileKind
from antibody.harness.inventory.classify import find_harness_file_kind

KIND_CASES = [
    ("GEMINI.md", HarnessFileKind.GEMINI_INSTRUCTIONS),
    (".github/instructions/a/b.instructions.md", HarnessFileKind.COPILOT_INSTRUCTIONS),
    (".github/prompts/a.prompt.md", HarnessFileKind.COMMAND),
    (".github/chatmodes/a.chatmode.md", HarnessFileKind.SUBAGENT),
    (".github/agents/a.agent.md", HarnessFileKind.SUBAGENT),
    (".windsurf/rules/a.md", HarnessFileKind.WINDSURF_RULE),
    (".windsurfrules", HarnessFileKind.WINDSURF_RULE),
    (".clinerules", HarnessFileKind.CONVENTIONS_INSTRUCTIONS),
    (".clinerules/a.md", HarnessFileKind.CONVENTIONS_INSTRUCTIONS),
    (".kiro/steering/a.md", HarnessFileKind.CONVENTIONS_INSTRUCTIONS),
    (".rules", HarnessFileKind.CONVENTIONS_INSTRUCTIONS),
    ("CONVENTIONS.md", HarnessFileKind.CONVENTIONS_INSTRUCTIONS),
    (".cursor/rules/a.mdc", HarnessFileKind.CURSOR_RULE),
    (".claude/settings.json", HarnessFileKind.AGENT_PERMISSIONS),
    (".claude/settings.local.json", HarnessFileKind.AGENT_PERMISSIONS),
    (".gemini/settings.json", HarnessFileKind.AGENT_PERMISSIONS),
    (".codex/config.toml", HarnessFileKind.AGENT_PERMISSIONS),
    (".pr_agent.toml", HarnessFileKind.REVIEWER_CONFIGURATION),
    (".qodo/a.md", HarnessFileKind.REVIEWER_CONFIGURATION),
    (".sourcery.yaml", HarnessFileKind.REVIEWER_CONFIGURATION),
    (".pre-commit-config.yaml", HarnessFileKind.GIT_HOOK),
    (".golangci.yml", HarnessFileKind.LINT_CONFIGURATION),
    ("clippy.toml", HarnessFileKind.LINT_CONFIGURATION),
    ("deny.toml", HarnessFileKind.LINT_CONFIGURATION),
    ("detekt.yml", HarnessFileKind.LINT_CONFIGURATION),
    (".rubocop.yml", HarnessFileKind.LINT_CONFIGURATION),
    (".swiftlint.yml", HarnessFileKind.LINT_CONFIGURATION),
    (".credo.exs", HarnessFileKind.LINT_CONFIGURATION),
    ("Directory.Build.props", HarnessFileKind.LINT_CONFIGURATION),
    (".sqlfluff", HarnessFileKind.LINT_CONFIGURATION),
    (".tflint.hcl", HarnessFileKind.LINT_CONFIGURATION),
    (".hadolint.yaml", HarnessFileKind.LINT_CONFIGURATION),
    (".shellcheckrc", HarnessFileKind.LINT_CONFIGURATION),
    ("rustfmt.toml", HarnessFileKind.FORMAT_CONFIGURATION),
    (".editorconfig", HarnessFileKind.FORMAT_CONFIGURATION),
    (".php-cs-fixer.dist.php", HarnessFileKind.FORMAT_CONFIGURATION),
    ("phpstan.neon", HarnessFileKind.TYPE_CONFIGURATION),
    ("psalm.xml", HarnessFileKind.TYPE_CONFIGURATION),
    ("analysis_options.yaml", HarnessFileKind.TYPE_CONFIGURATION),
    ("sorbet/config", HarnessFileKind.TYPE_CONFIGURATION),
    ("deptrac.yaml", HarnessFileKind.BOUNDARY_CONFIGURATION),
    ("packwerk.yml", HarnessFileKind.BOUNDARY_CONFIGURATION),
]


@pytest.mark.parametrize(("path", "kind"), KIND_CASES)
def test_harness_surface_is_classified(path: str, kind: HarnessFileKind) -> None:
    assert find_harness_file_kind(path) == kind


@pytest.mark.parametrize("path", ["Cargo.toml", "go.mod", "pom.xml", "src/main.go", "app.csproj"])
def test_manifests_and_source_are_not_harness_files(path: str) -> None:
    assert find_harness_file_kind(path) is None
