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
    assert configuration.model_preset is ModelPreset.BALANCED
    assert configuration.model_provider is ModelProvider.OPENROUTER
    assert configuration.maximum_open_pull_requests == 3
    assert configuration.is_trial_enabled is False
    assert configuration.budget_in_dollars_per_run == 1.0
    assert configuration.is_dry_run is True
