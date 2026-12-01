from __future__ import annotations

from typing import TYPE_CHECKING

from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

if TYPE_CHECKING:
    from antibody.ai.shared.syntax.schema import YamlLoader


def build_yaml_loader() -> YamlLoader:
    """Create the safe YAML loader.

    Returns:
        A loader that parses documents into plain data and never builds objects.
    """
    return YAML(typ="safe")


def is_valid_yaml(text: str) -> bool:
    """Tell whether text parses as one or more YAML documents.

    Args:
        text: The file content.

    Returns:
        True when every document parses.
    """
    try:
        list(build_yaml_loader().load_all(text))

    except YAMLError:
        return False

    return True
