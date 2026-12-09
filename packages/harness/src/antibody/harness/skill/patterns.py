import re

SKILL_FILE_PATTERN = re.compile(r"(?:.*/)?\.(?:agents|claude)/skills/([^/]+)/SKILL\.md")

FRONTMATTER_PATTERN = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n(.*))?\Z", re.DOTALL)

FIELD_PATTERN = re.compile(r"^([A-Za-z][\w-]*):[ \t]*(.*)$")

NAME_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

BLOCK_SCALAR_INDICATORS = frozenset({">", "|", ">-", "|-", ">+", "|+"})

NAME_MAX_CHARACTERS = 64
DESCRIPTION_MAX_CHARACTERS = 1024

QUOTES = ('"', "'")
