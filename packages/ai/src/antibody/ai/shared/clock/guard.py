from typing import override

from pydantic_ai import RunContext
from pydantic_ai.capabilities import AbstractCapability
from pydantic_ai.models import ModelRequestContext

from antibody.ai.shared.budget.exceptions import RunTimeExpiredError
from antibody.ai.shared.clock.create import has_time_expired
from antibody.ai.shared.clock.schema import RunDeadline


class DeadlineGuard[DependenciesT](AbstractCapability[DependenciesT]):
    def __init__(self, deadline: RunDeadline) -> None:
        self.deadline = deadline

    @override
    async def before_model_request(
        self, ctx: RunContext[DependenciesT], request_context: ModelRequestContext
    ) -> ModelRequestContext:
        """Stop the run between two requests once the wall-clock limit has passed.

        Raises:
            RunTimeExpiredError: When the deadline has passed. The request in flight is never cut.
        """
        if has_time_expired(self.deadline):
            raise RunTimeExpiredError

        return request_context
