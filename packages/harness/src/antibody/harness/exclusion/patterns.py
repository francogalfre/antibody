import re

EXCLUDED_DIRECTORY_NAMES: frozenset[str] = frozenset(
    {
        ".git",
        "node_modules",
        "bower_components",
        "site-packages",
        ".venv",
        "venv",
        "__pycache__",
        "dist",
        "build",
        "target",
        ".next",
        ".turbo",
        "vendor",
        "third_party",
        "fixtures",
        "fixture",
        "__fixtures__",
        "testdata",
        "__snapshots__",
    }
)

SKILL_SUPPORT_FOLDERS = r"(?:references|assets|examples|scripts)"
SKILL_TREE = r"(?:.*/)?skills/"
DOCUMENT_EXTENSIONS = r"(?:md|mdc|ya?ml)"
INSTRUCTION_NAMES = r"(?:AGENTS|CLAUDE|GEMINI|CONVENTIONS)\.md"

EXCLUDED_PATH_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(SKILL_TREE + r".+/" + SKILL_SUPPORT_FOLDERS + r"/.*"),
    re.compile(SKILL_TREE + r"(?:.+/)?" + INSTRUCTION_NAMES),
    re.compile(r"(?:.*/)?\.(?:agents|claude)/skills/(?!.*\." + DOCUMENT_EXTENSIONS + r"$).*"),
)
