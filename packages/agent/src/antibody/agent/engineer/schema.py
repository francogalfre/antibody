from collections.abc import Sequence
from dataclasses import dataclass

from pydantic_ai.messages import ModelMessage

from antibody.agent.budget.schema import SequentialBudget
from antibody.agent.outcome.schema import NoChangeNeeded
from antibody.agent.preset.schema import ModelAssignment
from antibody.agent.tools.schema import EngineerDependencies
from antibody.contracts.patch.schema import Patch


@dataclass(frozen=True)
class EngineerRequest:
    prompt: str
    history: Sequence[ModelMessage]
    dependencies: EngineerDependencies
    engineer: ModelAssignment
    budget: SequentialBudget


@dataclass(frozen=True)
class Proposal:
    output: Patch | NoChangeNeeded
    messages: Sequence[ModelMessage]
