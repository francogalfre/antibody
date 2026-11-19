from antibody.contracts.base.model import ContractModel
from antibody.harness.allowlist.enums import PathDenialReason


class PathVerdict(ContractModel):
    is_allowed: bool
    reason: PathDenialReason | None = None
