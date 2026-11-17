"""The contract models exported to JSON Schema, keyed by file name."""

from collections.abc import Mapping

from antibody.contracts.base.model import ContractModel
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.schema import RunReport
from antibody.contracts.state.schema import StateFile

EXPORTED_MODELS: Mapping[str, type[ContractModel]] = {
    "case": CaseFile,
    "configuration": AntibodyConfiguration,
    "finding": Finding,
    "group": Group,
    "harness": HarnessFile,
    "memory": MemoryFile,
    "patch": Patch,
    "report": RunReport,
    "state": StateFile,
}
