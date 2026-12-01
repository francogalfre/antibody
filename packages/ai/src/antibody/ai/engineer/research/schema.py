from dataclasses import dataclass
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field

from antibody.ai.engineer.research.enums import Ecosystem
from antibody.contracts.base.model import ContractModel


class ResearchOutcome(ContractModel):
    block: str | None
    refusal_reason: str | None


@dataclass
class ResearchUsage:
    calls_made: int = 0


class DocumentationClient(Protocol):
    async def fetch_documentation(self, library_name: str, topic: str) -> str | None:
        """Return documentation text for a library and a topic, or None when there is none."""
        ...


class RegistryClient(Protocol):
    async def fetch_latest_version(self, ecosystem: Ecosystem, package_name: str) -> str | None:
        """Return the latest stable version a public registry lists, or None."""
        ...


class PayloadModel(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)


class LibraryMatchPayload(PayloadModel):
    id: str


class LibrarySearchPayload(PayloadModel):
    results: list[LibraryMatchPayload]


class VersionPayload(PayloadModel):
    version: str


class PypiPayload(PayloadModel):
    info: VersionPayload


class CrateVersionPayload(PayloadModel):
    max_stable_version: str


class CratesPayload(PayloadModel):
    crate: CrateVersionPayload


class GoPayload(PayloadModel):
    version: str = Field(alias="Version")


class MavenDocumentPayload(PayloadModel):
    latest_version: str = Field(alias="latestVersion")


class MavenResponsePayload(PayloadModel):
    docs: list[MavenDocumentPayload]


class MavenPayload(PayloadModel):
    response: MavenResponsePayload


class PackagistPayload(PayloadModel):
    packages: dict[str, list[VersionPayload]]


class NugetPayload(PayloadModel):
    versions: list[str]
