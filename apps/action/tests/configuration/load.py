from pathlib import Path

import pytest
from pydantic import ValidationError

from antibody.action.configuration.load import load_configuration
from antibody.action.configuration.parse import parse_configuration_text
from antibody.ai.memory.storage.local import LocalTextFileSystem
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider

TEMPLATE_PATH = Path(__file__).resolve().parents[2] / "template" / "config.yml"

TEMPLATE_VALUES = {
    "__ANTIBODY_SUPPORTED_AGENTS__": "[claude_code]",
    "__ANTIBODY_FREQUENCY_IN_DAYS__": "3",
    "__ANTIBODY_MODEL_PROVIDER__": "openrouter",
    "__ANTIBODY_MODEL_PRESET__": "economy",
    "__ANTIBODY_BUDGET_IN_DOLLARS__": "2.5",
    "__ANTIBODY_TRIAL_ENABLED__": "false",
}


def test_missing_file_gives_defaults(tmp_path: Path) -> None:
    configuration = load_configuration(LocalTextFileSystem(), tmp_path)

    assert configuration.is_dry_run is True
    assert configuration.model_preset is ModelPreset.ECONOMY


def test_file_in_the_checkout_is_loaded(tmp_path: Path) -> None:
    (tmp_path / ".antibody").mkdir()
    (tmp_path / ".antibody" / "config.yml").write_text("is_dry_run: false\ngroups_per_run: 2\n")

    configuration = load_configuration(LocalTextFileSystem(), tmp_path)

    assert configuration.is_dry_run is False
    assert configuration.groups_per_run == 2


def test_the_workflow_template_configuration_is_valid() -> None:
    text = TEMPLATE_PATH.read_text()

    for placeholder, value in TEMPLATE_VALUES.items():
        text = text.replace(placeholder, value)

    configuration = parse_configuration_text(text)

    assert configuration.model_provider is ModelProvider.OPENROUTER
    assert configuration.budget_in_dollars_per_run == 2.5
    assert configuration.is_dry_run is False


def test_unknown_field_is_rejected() -> None:
    with pytest.raises(ValidationError):
        parse_configuration_text("surprise: true\n")
