"""Model for the summary of one run."""

from pydantic import AwareDatetime, Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.base.patterns import REPOSITORY_PATTERN
from antibody.contracts.group.schema import Group
from antibody.contracts.patch.schema import Patch


class RunReport(ContractModel):
    """What one run found, proposed and spent."""

    repository: str = Field(pattern=REPOSITORY_PATTERN)
    started_at: AwareDatetime
    finished_at: AwareDatetime
    findings_count: int = Field(ge=0)
    groups: tuple[Group, ...]
    patches: tuple[Patch, ...]
    skipped_group_fingerprints: tuple[str, ...]
    cost_in_dollars: float = Field(ge=0)
