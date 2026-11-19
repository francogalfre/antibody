from dataclasses import dataclass
from typing import Protocol

from antibody.contracts.base.model import ContractModel
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.memory.enums import MemorySectionName


class SkillCandidate(ContractModel):
    name: str
    description: str
    source_url: str
    publisher: str
    install_count: int


class SkillSearchOutcome(ContractModel):
    candidates: tuple[SkillCandidate, ...]
    refusal_reason: str | None


class PathVerdict(ContractModel):
    path: str
    is_writable: bool
    refusal_reason: str | None


class HarnessFileContent(ContractModel):
    path: str
    content: str | None
    refusal_reason: str | None


class HarnessReader(Protocol):
    def read_harness_file(self, path: str) -> str | None:
        """Return the content of a harness file, or None when it does not exist."""
        ...

    def list_harness_paths(self, topic_paths: tuple[str, ...]) -> tuple[str, ...]:
        """Return the harness file paths relevant to the given topic paths."""
        ...


class MemoryReader(Protocol):
    def read_memory_section(self, section: MemorySectionName) -> tuple[str, ...]:
        """Return the lines of one memory section."""
        ...


class SkillRegistry(Protocol):
    async def search_skills(self, query: str) -> tuple[SkillCandidate, ...]:
        """Search the skill registry and return ranked candidates."""
        ...


class PathPolicy(Protocol):
    def is_path_writable(self, path: str) -> bool:
        """Tell whether the write allowlist accepts a repository-relative path."""
        ...


@dataclass(frozen=True)
class AgentDependencies:
    case_file: CaseFile
    harness_reader: HarnessReader
    memory_reader: MemoryReader
    skill_registry: SkillRegistry
    path_policy: PathPolicy
