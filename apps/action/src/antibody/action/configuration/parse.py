from pydantic import JsonValue
from ruamel.yaml import YAML

from antibody.action.configuration.schema import YamlLoader
from antibody.contracts.configuration.schema import AntibodyConfiguration


def load_yaml_text(loader: YamlLoader, text: str) -> JsonValue:
    """Parse YAML text with the given loader."""
    return loader.load(text)


def parse_configuration_text(text: str) -> AntibodyConfiguration:
    """Parse the text of .antibody/config.yml into a validated configuration.

    Args:
        text: The YAML text. Empty text gives the defaults.

    Returns:
        The validated configuration.

    Raises:
        ValidationError: When a field is unknown or out of range.
    """
    loaded = load_yaml_text(YAML(typ="safe"), text)

    return AntibodyConfiguration.model_validate(loaded or {})
