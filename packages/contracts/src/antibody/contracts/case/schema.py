from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.base.patterns import REPOSITORY_PATTERN
from antibody.contracts.group.schema import Group
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.memory.schema import MemoryFile


class CaseFile(ContractModel):
    repository: str = Field(pattern=REPOSITORY_PATTERN)
    group: Group
    harness_files: tuple[HarnessFile, ...]
    memory: MemoryFile
