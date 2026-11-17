from antibody.contracts.base.model import ContractModel
from antibody.contracts.memory.enums import MemorySectionName


class MemorySection(ContractModel):
    name: MemorySectionName
    lines: tuple[str, ...]


class MemoryFile(ContractModel):
    sections: tuple[MemorySection, ...]
