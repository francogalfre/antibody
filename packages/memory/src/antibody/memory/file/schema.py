from antibody.contracts.base.model import ContractModel
from antibody.contracts.memory.enums import MemorySectionName


class SectionEdit(ContractModel):
    section_name: MemorySectionName
    lines: tuple[str, ...]
    comment_bodies: tuple[str, ...] = ()
