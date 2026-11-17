from antibody.contracts.base.model import ContractModel
from antibody.contracts.harness.enums import HarnessFileKind


class HarnessFile(ContractModel):
    path: str
    kind: HarnessFileKind
    content: str
