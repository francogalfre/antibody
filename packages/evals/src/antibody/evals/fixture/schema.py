from dataclasses import dataclass

from pydantic import Field

from antibody.contracts.base.model import ContractModel
from antibody.contracts.finding.schema import Finding
from antibody.contracts.harness.schema import HarnessFile
from antibody.evals.fixture.limits import MINIMUM_FINDINGS_PER_EXPECTED_PROBLEM


class ExpectedProblem(ContractModel):
    label: str = Field(min_length=1)
    finding_ids: tuple[str, ...] = Field(min_length=MINIMUM_FINDINGS_PER_EXPECTED_PROBLEM)


class ExpectedFile(ContractModel):
    problems: tuple[ExpectedProblem, ...]


@dataclass(frozen=True)
class Fixture:
    name: str
    findings: tuple[Finding, ...]
    harness_files: tuple[HarnessFile, ...]
    expected: ExpectedFile
