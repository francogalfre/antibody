from typing import override

from pydantic_ai import RunContext
from pydantic_ai.capabilities import AbstractCapability
from pydantic_ai.capabilities.abstract import ValidatedToolArgs
from pydantic_ai.messages import ModelResponse, ToolCallPart
from pydantic_ai.models import ModelRequestContext
from pydantic_ai.tools import ToolDefinition

from antibody.ai.shared.budget.charge import build_request_charge
from antibody.ai.shared.budget.exceptions import BudgetExhaustedError
from antibody.ai.shared.budget.log import log_model_request, log_tool_call
from antibody.ai.shared.budget.schema import ModelPrices, SequentialBudget
from antibody.ai.shared.budget.spend import record_role_request
from antibody.ai.shared.budget.track import should_stop_after_request
from antibody.ai.shared.models.enums import AgentRole


class SpendMeter[DependenciesT](AbstractCapability[DependenciesT]):
    def __init__(self, role: AgentRole, prices: ModelPrices, budget: SequentialBudget) -> None:
        self.role = role
        self.prices = prices
        self.budget = budget

    @override
    async def after_model_request(
        self,
        ctx: RunContext[DependenciesT],
        *,
        request_context: ModelRequestContext,
        response: ModelResponse,
    ) -> ModelResponse:
        """Charge the request to the budget and stop the run when nothing remains.

        Raises:
            BudgetExhaustedError: When this request used the last dollars of the budget.
        """
        charge = build_request_charge(self.role, self.prices, response)

        record_role_request(self.budget, charge)
        log_model_request(charge, self.budget)

        if should_stop_after_request(self.budget, self.role):
            raise BudgetExhaustedError

        return response

    @override
    async def after_tool_execute(
        self,
        ctx: RunContext[DependenciesT],
        *,
        call: ToolCallPart,
        tool_def: ToolDefinition,
        args: ValidatedToolArgs,
        result: object,
    ) -> object:
        """Log which tool ran and how many characters of answer the model gets back."""
        log_tool_call(self.role, call.tool_name, len(str(result)))

        return result
