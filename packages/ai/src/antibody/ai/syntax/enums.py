from enum import StrEnum


class SyntaxFormat(StrEnum):
    YAML = "yaml"
    JSON = "json"
    TOML = "toml"
    FRONTMATTER = "markdown frontmatter"
