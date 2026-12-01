from pathlib import PurePosixPath

from antibody.ai.shared.syntax.enums import SyntaxFormat

YAML_SUFFIXES = frozenset({".yml", ".yaml"})
MARKDOWN_SUFFIXES = frozenset({".md"})
JSON_NAMES_WITH_COMMENTS = frozenset(
    {"tsconfig.json", "jsconfig.json", ".oxlintrc.json", ".eslintrc.json", "biome.json"}
)


def detect_syntax_format(path: str) -> SyntaxFormat | None:
    """Tell which syntax a file must parse as, from its name.

    Args:
        path: Repository-relative path of the file.

    Returns:
        The format to check, or None for files that are not checked.
    """
    posix_path = PurePosixPath(path)
    suffix = posix_path.suffix.lower()

    if suffix in YAML_SUFFIXES:
        return SyntaxFormat.YAML

    if suffix == ".json" and posix_path.name not in JSON_NAMES_WITH_COMMENTS:
        return SyntaxFormat.JSON

    if suffix == ".toml":
        return SyntaxFormat.TOML

    if suffix in MARKDOWN_SUFFIXES:
        return SyntaxFormat.FRONTMATTER

    return None
