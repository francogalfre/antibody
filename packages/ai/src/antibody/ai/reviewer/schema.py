from dataclasses import dataclass
from typing import Annotated

from pydantic import Field
from pydantic_ai import BoolCriteria

from antibody.ai.reviewer.questions import (
    ADDRESSES_GROUP_FALSE,
    ADDRESSES_GROUP_QUESTION,
    ADDRESSES_GROUP_TRUE,
    CAUSE_FALSE,
    CAUSE_QUESTION,
    CAUSE_TRUE,
    CONSISTENT_FALSE,
    CONSISTENT_QUESTION,
    CONSISTENT_TRUE,
    OVERALL_FALSE,
    OVERALL_QUESTION,
    OVERALL_TRUE,
    SMALLEST_CHANGE_FALSE,
    SMALLEST_CHANGE_QUESTION,
    SMALLEST_CHANGE_TRUE,
    STRONGEST_RUNG_FALSE,
    STRONGEST_RUNG_QUESTION,
    STRONGEST_RUNG_TRUE,
    TESTABLE_FALSE,
    TESTABLE_QUESTION,
    TESTABLE_TRUE,
)
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.base.model import ContractModel
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.patch.schema import Patch


class ReviewVerdict(ContractModel):
    is_approved: bool
    reasons: tuple[str, ...]


class ReviewChecklist(ContractModel):
    addresses_group: Annotated[
        bool, BoolCriteria(true=ADDRESSES_GROUP_TRUE, false=ADDRESSES_GROUP_FALSE)
    ] = Field(description=ADDRESSES_GROUP_QUESTION)
    uses_strongest_rung: Annotated[
        bool, BoolCriteria(true=STRONGEST_RUNG_TRUE, false=STRONGEST_RUNG_FALSE)
    ] = Field(description=STRONGEST_RUNG_QUESTION)
    is_smallest_change: Annotated[
        bool, BoolCriteria(true=SMALLEST_CHANGE_TRUE, false=SMALLEST_CHANGE_FALSE)
    ] = Field(description=SMALLEST_CHANGE_QUESTION)
    is_consistent_with_harness: Annotated[
        bool, BoolCriteria(true=CONSISTENT_TRUE, false=CONSISTENT_FALSE)
    ] = Field(description=CONSISTENT_QUESTION)
    respects_failure_cause: Annotated[bool, BoolCriteria(true=CAUSE_TRUE, false=CAUSE_FALSE)] = (
        Field(description=CAUSE_QUESTION)
    )
    has_testable_rules: Annotated[bool, BoolCriteria(true=TESTABLE_TRUE, false=TESTABLE_FALSE)] = (
        Field(description=TESTABLE_QUESTION)
    )
    is_approved: Annotated[bool, BoolCriteria(true=OVERALL_TRUE, false=OVERALL_FALSE)] = Field(
        description=OVERALL_QUESTION
    )


class CitedFile(ContractModel):
    path: str
    excerpt: str


@dataclass(frozen=True)
class ReviewRequest:
    case_file: CaseFile
    patch: Patch
    reviewer: ModelAssignment
    budget: SequentialBudget
    decision: ModelAssignment | None = None
    cited_files: tuple[CitedFile, ...] = ()
