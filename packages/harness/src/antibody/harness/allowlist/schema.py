from antibody.contracts.base.model import ContractModel
from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.enums import PathDenialReason


class PathVerdict(ContractModel):
    tier: RiskTier
    reason: PathDenialReason | None = None

    @property
    def is_writable(self) -> bool:
        """Tell whether the tier allows Antibody to write the path."""
        return self.tier in (RiskTier.STANDARD, RiskTier.SENSITIVE)
