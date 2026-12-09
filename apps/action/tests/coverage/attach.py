from collections.abc import Sequence

from antibody.action.coverage.attach import attach_harness_coverage
from antibody.action.testing.builders import build_group
from antibody.contracts.harness.enums import HarnessFileKind
from antibody.contracts.harness.schema import HarnessFile

RULE_TEXT = "Never use any in the api package, it hides type errors."
OTHER_TEXT = "Run the formatter before every commit please."


class KeywordEmbedder:
    def __init__(self) -> None:
        self.calls = 0

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Point texts that mention any along one axis and the others along another."""
        self.calls += 1

        return [[1.0, 0.0] if " any " in f" {text.lower()} " else [0.0, 1.0] for text in texts]


def build_file(path: str, kind: HarnessFileKind, text: str) -> HarnessFile:
    return HarnessFile(path=path, kind=kind, content=text)


def test_close_files_are_attached_best_first_and_far_ones_are_not() -> None:
    files = (
        build_file("AGENTS.md", HarnessFileKind.AGENTS_INSTRUCTIONS, RULE_TEXT),
        build_file("lefthook.yml", HarnessFileKind.GIT_HOOK, OTHER_TEXT),
        build_file(".oxlintrc.json", HarnessFileKind.LINT_CONFIGURATION, RULE_TEXT + " (lint)"),
    )

    (group,) = attach_harness_coverage((build_group((1, 2)),), files, KeywordEmbedder())

    assert [item.path for item in group.harness_coverage] == ["AGENTS.md", ".oxlintrc.json"]
    assert [item.is_enforced for item in group.harness_coverage] == [False, True]


def test_nothing_is_embedded_without_groups_or_text() -> None:
    embedder = KeywordEmbedder()
    files = (build_file("AGENTS.md", HarnessFileKind.AGENTS_INSTRUCTIONS, RULE_TEXT),)

    assert attach_harness_coverage((), files, embedder) == ()
    assert attach_harness_coverage((build_group((1, 2)),), (), embedder)[0].harness_coverage == ()
    assert embedder.calls == 0


def test_skill_references_never_cover_a_rule() -> None:
    files = (
        build_file(
            ".agents/skills/building-pydantic-ai-agents/references/ARCHITECTURE.md",
            HarnessFileKind.AGENTS_INSTRUCTIONS,
            RULE_TEXT,
        ),
        build_file(".agents/skills/vendor/SKILL.md", HarnessFileKind.SKILL, RULE_TEXT),
    )

    (group,) = attach_harness_coverage((build_group((1, 2)),), files, KeywordEmbedder())

    assert group.harness_coverage == ()


def test_instruction_rule_hook_and_lint_files_still_cover() -> None:
    kinds = (
        HarnessFileKind.CLAUDE_RULE,
        HarnessFileKind.CURSOR_RULE,
        HarnessFileKind.GIT_HOOK,
        HarnessFileKind.LINT_CONFIGURATION,
    )
    files = tuple(
        build_file(f"file{index}.md", kind, RULE_TEXT) for index, kind in enumerate(kinds)
    )

    (group,) = attach_harness_coverage((build_group((1, 2)),), files, KeywordEmbedder())

    assert len(group.harness_coverage) == 3
