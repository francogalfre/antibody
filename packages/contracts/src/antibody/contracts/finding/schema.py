from pydantic import AwareDatetime, Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.base.patterns import REPOSITORY_PATTERN
from antibody.contracts.finding.enums import FindingOrigin, FindingSource, Severity
from antibody.contracts.finding.limits import PROBLEM_MAX_LENGTH
from antibody.contracts.harness.enums import HarnessLayer


class Interpretation(ContractModel):
    problem: str = Field(min_length=1, max_length=PROBLEM_MAX_LENGTH)
    severity: Severity
    suggested_layer: HarnessLayer | None


class Finding(ContractModel):
    id: str
    source: FindingSource
    origin: FindingOrigin
    repository: str = Field(pattern=REPOSITORY_PATTERN)
    pull_request_number: int = Field(ge=1)
    author_login: str
    body: str
    path: str | None
    line: int | None = Field(ge=1)
    url: str
    created_at: AwareDatetime
    interpretation: Interpretation | None = None
    is_agent_authored: bool = False
