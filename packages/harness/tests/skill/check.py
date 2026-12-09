import pytest

from antibody.harness.skill.check import check_skill_file
from antibody.harness.skill.enums import SkillRefusal

PATH = ".agents/skills/release/SKILL.md"
VALID = "---\nname: release\ndescription: Use when cutting a release.\n---\n\n1. Tag it.\n"


def test_a_valid_skill_is_accepted() -> None:
    assert check_skill_file(PATH, VALID) is None


def test_a_claude_skill_is_accepted() -> None:
    assert check_skill_file(".claude/skills/release/SKILL.md", VALID) is None


def test_other_files_are_not_checked() -> None:
    assert check_skill_file(".agents/skills/release/notes.md", "no frontmatter") is None
    assert check_skill_file("AGENTS.md", "no frontmatter") is None


def test_a_deletion_is_not_checked() -> None:
    assert check_skill_file(PATH, None) is None


def test_folded_description_is_accepted() -> None:
    text = "---\nname: release\ndescription: >\n  Use when cutting\n  a release.\n---\nSteps.\n"

    assert check_skill_file(PATH, text) is None


def test_quoted_values_are_accepted() -> None:
    text = "---\nname: \"release\"\ndescription: 'Use when cutting a release.'\n---\nSteps.\n"

    assert check_skill_file(PATH, text) is None


@pytest.mark.parametrize(
    ("text", "refusal"),
    [
        ("# Release\n", SkillRefusal.NO_FRONTMATTER),
        ("---\ndescription: Use it.\n---\nSteps.\n", SkillRefusal.MISSING_NAME),
        ("---\nname: other\ndescription: Use it.\n---\nSteps.\n", SkillRefusal.BAD_NAME),
        ("---\nname: Release\ndescription: Use it.\n---\nSteps.\n", SkillRefusal.BAD_NAME),
        ("---\nname: release\n---\nSteps.\n", SkillRefusal.MISSING_DESCRIPTION),
        ("---\nname: release\ndescription:\n---\nSteps.\n", SkillRefusal.MISSING_DESCRIPTION),
        (
            f"---\nname: release\ndescription: {'a' * 1025}\n---\nSteps.\n",
            SkillRefusal.LONG_DESCRIPTION,
        ),
        ("---\nname: release\ndescription: Use it.\n---\n", SkillRefusal.EMPTY_BODY),
        ("---\nname: release\ndescription: Use it.\n---\n\n  \n", SkillRefusal.EMPTY_BODY),
    ],
)
def test_a_broken_skill_is_refused_with_a_fixed_sentence(text: str, refusal: SkillRefusal) -> None:
    assert check_skill_file(PATH, text) is refusal
