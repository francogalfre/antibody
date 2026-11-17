"""Models for the structured memory file."""

from enum import StrEnum

from antibody.contracts.base.model import ContractModel


class MemorySectionName(StrEnum):
    """The fixed sections of the memory file."""

    OVERVIEW = "overview"
    STACK = "stack"
    COMMANDS = "commands"
    CONVENTIONS = "conventions"
    DECISIONS = "decisions"
    REJECTED = "rejected"
    QUESTIONS = "questions"


class MemorySection(ContractModel):
    """One named section and its lines."""

    name: MemorySectionName
    lines: tuple[str, ...]


class MemoryFile(ContractModel):
    """The whole memory file."""

    sections: tuple[MemorySection, ...]
