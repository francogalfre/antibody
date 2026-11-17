from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field

from antibody.contracts.base.model import ContractModel


class SkillCandidate(ContractModel):
    id: str
    source: str
    name: str
    install_count: int = Field(ge=0)


class SkillsShSkill(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore")

    id: str
    source: str
    name: str
    installs: int = Field(ge=0)


class SkillsShSearchResponse(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore")

    skills: tuple[SkillsShSkill, ...]


class SkillRegistry(Protocol):
    async def search_skills(self, query: str) -> tuple[SkillCandidate, ...]:
        """Search the registry for skills matching a topic.

        Args:
            query: Free text topic.

        Returns:
            Candidates with their install counts.
        """
        ...
