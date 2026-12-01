import pytest
from pydantic import ValidationError

from antibody.contracts.configuration.defaults import MINIMUM_BUDGET_IN_DOLLARS_PER_RUN
from antibody.contracts.configuration.enums import ModelPreset, ModelProvider
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.finding.enums import FindingSource


def test_empty_configuration_uses_defaults() -> None:
    configuration = AntibodyConfiguration()

    assert configuration.version == 1
    assert configuration.lookback_in_days == 90
    assert configuration.minimum_pull_requests_per_group == 3
    assert configuration.sources == tuple(FindingSource)
    assert configuration.ignored_authors == ()
    assert configuration.model_preset is ModelPreset.ECONOMY
    assert configuration.model_provider is ModelProvider.OPENROUTER
    assert configuration.maximum_open_pull_requests == 3
    assert configuration.is_trial_enabled is False
    assert configuration.budget_in_dollars_per_run == 1.0
    assert configuration.is_dry_run is True


def test_budget_below_the_minimum_is_rejected() -> None:
    with pytest.raises(ValidationError):
        AntibodyConfiguration(budget_in_dollars_per_run=MINIMUM_BUDGET_IN_DOLLARS_PER_RUN / 2)


def test_budget_at_the_minimum_is_accepted() -> None:
    configuration = AntibodyConfiguration(
        budget_in_dollars_per_run=MINIMUM_BUDGET_IN_DOLLARS_PER_RUN
    )

    assert configuration.budget_in_dollars_per_run == MINIMUM_BUDGET_IN_DOLLARS_PER_RUN
