from antibody.contracts.base.model import ContractModel
from antibody.harness.settings.enums import SettingsRefusal


class SettingsVerdict(ContractModel):
    reason: SettingsRefusal | None = None

    @property
    def is_allowed(self) -> bool:
        """Tell whether the settings change may be written."""
        return self.reason is None
