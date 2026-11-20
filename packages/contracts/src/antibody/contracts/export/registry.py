from collections.abc import Mapping

from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.base.model import ContractModel
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.diagnosis.schema import Diagnosis
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.schema import RunReport
from antibody.contracts.state.schema import StateFile
from antibody.contracts.trial.schema import TrialResult

EXPORTED_MODELS: Mapping[str, type[ContractModel]] = {
    "audit": HarnessAudit,
    "case": CaseFile,
    "configuration": AntibodyConfiguration,
    "diagnosis": Diagnosis,
    "finding": Finding,
    "group": Group,
    "harness": HarnessFile,
    "memory": MemoryFile,
    "patch": Patch,
    "report": RunReport,
    "state": StateFile,
    "trial": TrialResult,
}
