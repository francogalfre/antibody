from typing import Self

from pydantic import Field, model_validator

from antibody.contracts.base.model import ContractModel
from antibody.contracts.trial.enums import JudgeMethod, TrialAgent
from antibody.contracts.trial.limits import EXPLANATION_MAX_LENGTH, RUNS_PER_SIDE
from antibody.contracts.trial.messages import (
    COUNTS_ABOVE_RUNS_MESSAGE,
    REPEATED_COUNT_ABOVE_RUNS_MESSAGE,
    UNDETERMINED_VERDICT_MESSAGE,
)


class JudgeVerdict(ContractModel):
    is_problem_repeated: bool | None
    method: JudgeMethod
    explanation: str = Field(max_length=EXPLANATION_MAX_LENGTH)

    @model_validator(mode="after")
    def require_answer_unless_undetermined(self) -> Self:
        """Require no repeat answer for an undetermined verdict and one for every other.

        Returns:
            The validated verdict.

        Raises:
            ValueError: When the method and the answer disagree.
        """
        is_undetermined = self.method is JudgeMethod.UNDETERMINED

        if is_undetermined is not (self.is_problem_repeated is None):
            raise ValueError(UNDETERMINED_VERDICT_MESSAGE)

        return self


class TrialResult(ContractModel):
    group_fingerprint: str
    agent: TrialAgent
    task_pull_request_number: int = Field(ge=1)
    runs_per_side: int = Field(default=RUNS_PER_SIDE, ge=1)
    repeated_without_patch_count: int = Field(ge=0)
    repeated_with_patch_count: int = Field(ge=0)
    undetermined_without_patch_count: int = Field(default=0, ge=0)
    undetermined_with_patch_count: int = Field(default=0, ge=0)
    verdicts: tuple[JudgeVerdict, ...]

    @model_validator(mode="after")
    def require_counts_within_runs(self) -> Self:
        """Reject repeat counts larger than the runs on that side.

        Returns:
            The validated trial result.

        Raises:
            ValueError: When a count is larger than the runs per side.
        """
        largest_count = max(self.repeated_without_patch_count, self.repeated_with_patch_count)

        if largest_count > self.runs_per_side:
            raise ValueError(REPEATED_COUNT_ABOVE_RUNS_MESSAGE)

        without_total = self.repeated_without_patch_count + self.undetermined_without_patch_count
        with_total = self.repeated_with_patch_count + self.undetermined_with_patch_count

        if max(without_total, with_total) > self.runs_per_side:
            raise ValueError(COUNTS_ABOVE_RUNS_MESSAGE)

        return self
