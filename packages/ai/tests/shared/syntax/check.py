import pytest

from antibody.ai.shared.syntax.check import find_syntax_problems
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction, RunMode
from antibody.contracts.patch.schema import Patch, PatchFile


def build_patch_with(path: str, content: str) -> Patch:
    return Patch(
        mode=RunMode.IMPROVEMENT,
        group_fingerprint="fingerprint-1",
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        risk_tier=RiskTier.STANDARD,
        title="Title",
        summary="Summary",
        reasoning="Reasoning",
        files=(PatchFile(path=path, action=PatchAction.REPLACE, content=content, reason="Why"),),
        evidence_urls=("https://example.test/comment/1",),
    )


@pytest.mark.parametrize(
    ("path", "content"),
    [
        ("lefthook.yml", "pre-commit:\n  commands:\n    lint:\n      run: ruff check\n"),
        ("config.json", '{"a": 1}'),
        ("tsconfig.json", '{\n  // comment\n  "a": 1\n}'),
        ("pyproject.toml", "[tool.ruff]\nline-length = 100\n"),
        ("AGENTS.md", "No frontmatter, just text: with colons."),
        (".claude/rules/api.md", "---\npaths:\n  - src/api/**\n---\n\nUse hints.\n"),
        ("src/app.py", "def broken(:"),
    ],
)
def test_valid_or_unchecked_files_have_no_problems(path: str, content: str) -> None:
    assert find_syntax_problems(build_patch_with(path, content)) == ()


@pytest.mark.parametrize(
    ("path", "content", "format_name"),
    [
        ("lefthook.yml", "a: [unclosed", "yaml"),
        ("config.json", '{"a": ', "json"),
        ("pyproject.toml", "[tool\nx = ", "toml"),
        (".claude/rules/api.md", "---\npaths: [unclosed\n---\ntext", "markdown frontmatter"),
        (".claude/rules/api.md", "---\npaths: x\nno closing fence", "markdown frontmatter"),
    ],
)
def test_broken_files_get_a_sentence_without_their_content(
    path: str, content: str, format_name: str
) -> None:
    problems = find_syntax_problems(build_patch_with(path, content))

    assert problems == (f"{path} is not valid {format_name}: fix its syntax and stage it again.",)
