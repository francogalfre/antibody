from dataclasses import dataclass
from typing import Self

from pydantic import Field, model_validator

from antibody.ai.judge.messages import MODEL_SIGNAL_MESSAGE
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.base.model import ContractModel
from antibody.contracts.trial.enums import JudgeMethod
from antibody.contracts.trial.limits import EXPLANATION_MAX_LENGTH


class DeterministicSignal(ContractModel):
    method: JudgeMethod
    has_problem: bool
    detail: str = Field(max_length=EXPLANATION_MAX_LENGTH)

    @model_validator(mode="after")
    def require_a_deterministic_method(self) -> Self:
        """Reject a signal that claims to come from a model.

        Returns:
            The validated signal.

        Raises:
            ValueError: When the method is model.
        """
        if self.method is JudgeMethod.MODEL:
            raise ValueError(MODEL_SIGNAL_MESSAGE)

        return self


class ModelJudgment(ContractModel):
    is_problem_repeated: bool
    explanation: str = Field(max_length=EXPLANATION_MAX_LENGTH)


@dataclass(frozen=True)
class JudgeRequest:
    signal: DeterministicSignal | None
    original_comment: str
    trial_output: str
    judge: ModelAssignment
    budget: SequentialBudget


class RepetitionAnswer(ContractModel):
    is_problem_repeated: bool


@dataclass(frozen=True)
class DecisionJudgeRequest:
    problem_statement: str
    report_excerpt: str
    decision: ModelAssignment
    budget: SequentialBudget
