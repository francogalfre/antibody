from collections.abc import Sequence
from dataclasses import dataclass

from pydantic_ai.messages import ModelMessage

from antibody.agent.budget.schema import ModelPrices, SequentialBudget
from antibody.agent.outcome.schema import NoChangeNeeded
from antibody.agent.preset.schema import ModelAssignment
from antibody.agent.tools.schema import AgentDependencies
from antibody.contracts.patch.schema import Patch


@dataclass(frozen=True)
class GroupRunInput:
    dependencies: AgentDependencies
    proposer: ModelAssignment
    critic: ModelAssignment
    budget: SequentialBudget


@dataclass(frozen=True)
class ProposalRequest:
    run_input: GroupRunInput
    prompt: str
    history: Sequence[ModelMessage]


@dataclass(frozen=True)
class BudgetedCall[DependenciesT]:
    prompt: str
    prices: ModelPrices
    budget: SequentialBudget
    dependencies: DependenciesT
    history: Sequence[ModelMessage] = ()


@dataclass(frozen=True)
class Proposal:
    output: Patch | NoChangeNeeded
    messages: Sequence[ModelMessage]
