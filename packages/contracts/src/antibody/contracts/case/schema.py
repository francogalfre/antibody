from typing import Self

from pydantic import Field, model_validator

from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.base.model import ContractModel
from antibody.contracts.base.patterns import REPOSITORY_PATTERN
from antibody.contracts.case.messages import (
    AUDIT_CASE_WITHOUT_AUDIT_MESSAGE,
    IMPROVEMENT_WITHOUT_GROUP_MESSAGE,
)
from antibody.contracts.configuration.enums import SupportedAgent
from antibody.contracts.group.schema import Group
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.patch.enums import RunMode

AUDIT_MODES = frozenset({RunMode.INITIAL_VACCINE, RunMode.UPKEEP})


class CaseFile(ContractModel):
    repository: str = Field(pattern=REPOSITORY_PATTERN)
    mode: RunMode
    supported_agents: tuple[SupportedAgent, ...]
    group: Group | None
    audit: HarnessAudit | None
    harness_files: tuple[HarnessFile, ...]
    memory: MemoryFile

    @model_validator(mode="after")
    def require_input_for_mode(self) -> Self:
        """Require a group for an improvement and an audit for the vaccine and upkeep.

        Returns:
            The validated case file.

        Raises:
            ValueError: When the input the mode needs is missing.
        """
        if self.mode is RunMode.IMPROVEMENT and self.group is None:
            raise ValueError(IMPROVEMENT_WITHOUT_GROUP_MESSAGE)

        if self.mode in AUDIT_MODES and self.audit is None:
            raise ValueError(AUDIT_CASE_WITHOUT_AUDIT_MESSAGE)

        return self
