from enum import StrEnum


class SkillRefusal(StrEnum):
    NO_FRONTMATTER = "A skill file starts with a frontmatter block between two --- lines."
    MISSING_NAME = "The skill frontmatter needs a name."
    BAD_NAME = (
        "The skill name is lowercase words joined by hyphens, at most 64 characters, "
        "and equal to the folder name."
    )
    MISSING_DESCRIPTION = "The skill frontmatter needs a description that says when to use it."
    LONG_DESCRIPTION = "The skill description is at most 1024 characters."
    EMPTY_BODY = "A skill needs steps after its frontmatter."
