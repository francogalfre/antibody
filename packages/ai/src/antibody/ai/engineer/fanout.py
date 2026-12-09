from typing import override

from pydantic_ai import ModelRetry, RunContext
from pydantic_ai.capabilities import AbstractCapability
from pydantic_ai.messages import ModelResponse, ToolCallPart
from pydantic_ai.models import ModelRequestContext

from antibody.ai.engineer.limits import TOOL_CALLS_PER_RESPONSE_MAX_COUNT
from antibody.ai.engineer.messages import TOO_MANY_TOOL_CALLS_MESSAGE
from antibody.ai.engineer.schema import EngineerDependencies


class ResponseToolCallsGuard(AbstractCapability[EngineerDependencies]):
    @override
    async def after_model_request(
        self,
        ctx: RunContext[EngineerDependencies],
        *,
        request_context: ModelRequestContext,
        response: ModelResponse,
    ) -> ModelResponse:
        """Refuse a response that asks for more tool calls than one response may carry.

        Runs before any tool of the response, so the extra calls never execute.

        Args:
            ctx: The run context of the engineer.
            request_context: The request of the model, unused.
            response: The response the model returned.

        Returns:
            The same response when it asks for few enough calls.

        Raises:
            ModelRetry: When the response asks for more calls than one response may carry.
        """
        requested_count = sum(1 for part in response.parts if isinstance(part, ToolCallPart))

        if requested_count > TOOL_CALLS_PER_RESPONSE_MAX_COUNT:
            raise ModelRetry(
                TOO_MANY_TOOL_CALLS_MESSAGE.format(
                    requested=requested_count, maximum=TOOL_CALLS_PER_RESPONSE_MAX_COUNT
                )
            )

        return response
