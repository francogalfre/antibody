from dataclasses import replace
from typing import override

import structlog
from pydantic_ai import RunContext
from pydantic_ai.capabilities import AbstractCapability
from pydantic_ai.messages import ModelResponse, ToolCallPart
from pydantic_ai.models import ModelRequestContext
from pydantic_ai.tools import ToolDefinition
from pydantic_ai.usage import UsageLimits

from antibody.ai.engineer.limits import (
    CAPABILITY_LOADS_MAX_COUNT,
    FINAL_ANSWER_REQUESTS_RESERVED,
    FINAL_ANSWER_TOOL_CALLS_RESERVED,
    LOAD_CAPABILITY_TOOL_NAME,
    READ_TOOL_CALLS_MAX_COUNT,
    READ_TOOL_NAMES,
)
from antibody.ai.engineer.schema import EngineerDependencies

logger = structlog.get_logger()


class FinalAnswerGuard(AbstractCapability[EngineerDependencies]):
    def __init__(
        self,
        usage_limits: UsageLimits | None,
        read_tool_calls_max_count: int = READ_TOOL_CALLS_MAX_COUNT,
    ) -> None:
        self.request_limit = usage_limits.request_limit if usage_limits else None
        self.tool_calls_limit = usage_limits.tool_calls_limit if usage_limits else None
        self.read_tool_calls_max_count = read_tool_calls_max_count

    def is_final_answer_due(self, ctx: RunContext[EngineerDependencies]) -> bool:
        """Tell whether the run is close enough to its limits that only an answer is left."""
        is_request_limit_near = (
            self.request_limit is not None
            and self.request_limit - ctx.usage.requests <= FINAL_ANSWER_REQUESTS_RESERVED
        )
        is_tool_limit_near = (
            self.tool_calls_limit is not None
            and self.tool_calls_limit - ctx.usage.tool_calls <= FINAL_ANSWER_TOOL_CALLS_RESERVED
        )

        return is_request_limit_near or is_tool_limit_near

    def count_capability_loads(self, ctx: RunContext[EngineerDependencies]) -> int:
        """Count the playbooks the model has already asked to load."""
        return sum(
            1
            for message in ctx.messages
            if isinstance(message, ModelResponse)
            for part in message.parts
            if isinstance(part, ToolCallPart) and part.tool_name == LOAD_CAPABILITY_TOOL_NAME
        )

    @override
    async def before_model_request(
        self, ctx: RunContext[EngineerDependencies], request_context: ModelRequestContext
    ) -> ModelRequestContext:
        """Take the load tool away after two playbook loads, so the model starts writing.

        The load tool is added after prepare_tools runs, so it can only be removed here.
        """
        if self.count_capability_loads(ctx) < CAPABILITY_LOADS_MAX_COUNT:
            return request_context

        parameters = request_context.model_request_parameters
        function_tools = [
            tool for tool in parameters.function_tools if tool.name != LOAD_CAPABILITY_TOOL_NAME
        ]

        return replace(
            request_context,
            model_request_parameters=replace(parameters, function_tools=function_tools),
        )

    @override
    async def prepare_tools(
        self, ctx: RunContext[EngineerDependencies], tool_defs: list[ToolDefinition]
    ) -> list[ToolDefinition]:
        """Stop reading after a few calls and leave only the final answer near the limits.

        Past the read allowance the read tools disappear, so the model writes and submits.
        Near the request or tool call limit every function tool disappears, so the model must
        submit or decline instead of being dropped by the limit.
        """
        if self.is_final_answer_due(ctx):
            logger.info("engineer.final_answer_forced", tool_calls=ctx.usage.tool_calls)
            return []

        if ctx.usage.tool_calls >= self.read_tool_calls_max_count:
            return [tool for tool in tool_defs if tool.name not in READ_TOOL_NAMES]

        return tool_defs
