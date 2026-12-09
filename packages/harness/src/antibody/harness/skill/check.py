from antibody.harness.skill.enums import SkillRefusal
from antibody.harness.skill.frontmatter import parse_frontmatter_fields
from antibody.harness.skill.patterns import (
    DESCRIPTION_MAX_CHARACTERS,
    FRONTMATTER_PATTERN,
    NAME_MAX_CHARACTERS,
    NAME_PATTERN,
    SKILL_FILE_PATTERN,
)


def _is_name_valid(name: str, folder_name: str) -> bool:
    return (
        len(name) <= NAME_MAX_CHARACTERS
        and NAME_PATTERN.fullmatch(name) is not None
        and name == folder_name
    )


def _find_field_refusal(fields: dict[str, str], folder_name: str) -> SkillRefusal | None:
    name = fields.get("name", "")
    description = fields.get("description", "")

    if not name:
        return SkillRefusal.MISSING_NAME

    if not _is_name_valid(name, folder_name):
        return SkillRefusal.BAD_NAME

    if not description:
        return SkillRefusal.MISSING_DESCRIPTION

    if len(description) > DESCRIPTION_MAX_CHARACTERS:
        return SkillRefusal.LONG_DESCRIPTION

    return None


def check_skill_file(path: str, proposed_text: str | None) -> SkillRefusal | None:
    """Check the frontmatter and body of a repository skill file.

    Args:
        path: Path relative to the repository root.
        proposed_text: The content the patch writes, or None for a deletion.

    Returns:
        A fixed refusal when the path is a SKILL.md file with a broken frontmatter, otherwise
        None. Other paths and deletions are not checked here.
    """
    path_match = SKILL_FILE_PATTERN.fullmatch(path)

    if path_match is None or proposed_text is None:
        return None

    frontmatter_match = FRONTMATTER_PATTERN.match(proposed_text)

    if frontmatter_match is None:
        return SkillRefusal.NO_FRONTMATTER

    fields = parse_frontmatter_fields(frontmatter_match.group(1))
    refusal = _find_field_refusal(fields, path_match.group(1))

    if refusal is not None:
        return refusal

    if not (frontmatter_match.group(2) or "").strip():
        return SkillRefusal.EMPTY_BODY

    return None
