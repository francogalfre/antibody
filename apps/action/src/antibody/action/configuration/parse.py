from typing import Protocol

from ruamel.yaml import YAML

from antibody.contracts.configuration.schema import AntibodyConfiguration


class YamlLoader(Protocol):
    def load(self, stream: str) -> object:
        """Parse YAML text into plain Python values."""
        ...


def load_yaml_text(loader: YamlLoader, text: str) -> object:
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
