from pydantic_ai import RunContext
from pydantic_ai.messages import ModelMessage, ModelResponse, ToolCallPart
from pydantic_ai.models import ModelRequestContext, ModelRequestParameters
from pydantic_ai.models.test import TestModel
from pydantic_ai.tools import ToolDefinition
from pydantic_ai.usage import RunUsage, UsageLimits

from antibody.ai.engineer.finish import FinalAnswerGuard
from antibody.ai.engineer.limits import (
    CAPABILITY_LOADS_MAX_COUNT,
    FIRST_PASS_READ_TOOL_CALLS_MAX_COUNT,
    LOAD_CAPABILITY_TOOL_NAME,
    READ_TOOL_CALLS_MAX_COUNT,
)
from antibody.ai.engineer.schema import EngineerDependencies

TOOLS = [ToolDefinition(name=name) for name in ("read_file", "write_harness_file", "run_check")]


def build_context(
    dependencies: EngineerDependencies,
    *,
    requests: int,
    tool_calls: int,
    messages: list[ModelMessage] | None = None,
) -> RunContext[EngineerDependencies]:
    usage = RunUsage(requests=requests, tool_calls=tool_calls)

    return RunContext(deps=dependencies, model=TestModel(), usage=usage, messages=messages or [])


async def prepare_names(
    dependencies: EngineerDependencies, *, requests: int, tool_calls: int
) -> list[str]:
    guard = FinalAnswerGuard(UsageLimits(request_limit=24, tool_calls_limit=20))
    context = build_context(dependencies, requests=requests, tool_calls=tool_calls)

    return [tool.name for tool in await guard.prepare_tools(context, TOOLS)]


async def test_every_tool_is_offered_at_the_start(dependencies: EngineerDependencies) -> None:
    names = await prepare_names(dependencies, requests=1, tool_calls=0)

    assert names == ["read_file", "write_harness_file", "run_check"]


async def test_read_tools_disappear_after_the_read_allowance(
    dependencies: EngineerDependencies,
) -> None:
    names = await prepare_names(dependencies, requests=8, tool_calls=READ_TOOL_CALLS_MAX_COUNT)

    assert names == ["write_harness_file", "run_check"]


async def test_the_first_pass_stops_reading_after_three_calls(
    dependencies: EngineerDependencies,
) -> None:
    guard = FinalAnswerGuard(
        UsageLimits(request_limit=24, tool_calls_limit=20),
        FIRST_PASS_READ_TOOL_CALLS_MAX_COUNT,
    )
    context = build_context(
        dependencies, requests=2, tool_calls=FIRST_PASS_READ_TOOL_CALLS_MAX_COUNT
    )

    names = [tool.name for tool in await guard.prepare_tools(context, TOOLS)]

    assert names == ["write_harness_file", "run_check"]


async def test_only_the_final_answer_is_left_near_the_tool_call_limit(
    dependencies: EngineerDependencies,
) -> None:
    assert await prepare_names(dependencies, requests=10, tool_calls=16) == []


async def test_only_the_final_answer_is_left_near_the_request_limit(
    dependencies: EngineerDependencies,
) -> None:
    assert await prepare_names(dependencies, requests=21, tool_calls=3) == []


def build_load_messages(load_count: int) -> list[ModelMessage]:
    return [
        ModelResponse(
            parts=[ToolCallPart(tool_name=LOAD_CAPABILITY_TOOL_NAME, args={"id": "lint"})]
        )
        for _ in range(load_count)
    ]


async def test_the_load_tool_disappears_after_two_playbook_loads(
    dependencies: EngineerDependencies,
) -> None:
    guard = FinalAnswerGuard(UsageLimits(request_limit=24, tool_calls_limit=20))
    offered_counts: list[int] = []

    for load_count in (CAPABILITY_LOADS_MAX_COUNT - 1, CAPABILITY_LOADS_MAX_COUNT):
        context = build_context(
            dependencies,
            requests=3,
            tool_calls=load_count,
            messages=build_load_messages(load_count),
        )
        parameters = ModelRequestParameters(
            function_tools=[
                ToolDefinition(name=name) for name in ("read_file", LOAD_CAPABILITY_TOOL_NAME)
            ]
        )
        request_context = ModelRequestContext(
            model=TestModel(), messages=[], model_settings=None, model_request_parameters=parameters
        )

        result = await guard.before_model_request(context, request_context)
        offered_counts.append(len(result.model_request_parameters.function_tools))

    assert offered_counts == [2, 1]
