from pathlib import Path

from pydantic import Field

from antibody.contracts.audit.limits import CHECK_TITLE_MAX_LENGTH
from antibody.contracts.base.model import ContractModel
from antibody.contracts.base.patterns import REPOSITORY_PATTERN
from antibody.contracts.configuration.enums import SupportedAgent
from antibody.contracts.harness.enums import HarnessLayer
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.language.enums import Language
from antibody.contracts.tool.schema import DetectedTool


class AuditInput(ContractModel):
    repository: str = Field(pattern=REPOSITORY_PATTERN)
    checkout_directory: Path
    harness_files: tuple[HarnessFile, ...]
    detected_tools: tuple[DetectedTool, ...]
    languages: frozenset[Language] = frozenset()
    repository_paths: tuple[str, ...] = ()
    supported_agents: tuple[SupportedAgent, ...] = ()


class AuditRule(ContractModel):
    id: str
    layer: HarnessLayer
    title: str = Field(max_length=CHECK_TITLE_MAX_LENGTH)
    weight: int = Field(gt=0)


class RuleOutcome(ContractModel):
    is_passing: bool
    detail: str
    evidence_paths: tuple[str, ...] = ()
