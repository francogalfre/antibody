import pytest
from pydantic_ai import RunContext
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import RunUsage

from antibody.ai.engineer.limits import MEMORY_UPDATES_MAX_COUNT
from antibody.ai.engineer.memory import read_memory, update_memory
from antibody.ai.engineer.messages import MEMORY_UPDATES_EXHAUSTED_REASON
from antibody.ai.engineer.paths import MEMORY_PATH
from antibody.ai.engineer.schema import EngineerDependencies
from antibody.contracts.memory.enums import MemorySectionName


@pytest.fixture
def run_context(dependencies: EngineerDependencies) -> RunContext[EngineerDependencies]:
    return RunContext(deps=dependencies, model=TestModel(), usage=RunUsage())


def test_read_memory_quotes_the_section(run_context: RunContext[EngineerDependencies]) -> None:
    outcome = read_memory(run_context, MemorySectionName.STACK)

    assert outcome.block.startswith('<memory_section name="stack">')


def test_update_memory_stages_the_memory_file(
    run_context: RunContext[EngineerDependencies],
) -> None:
    outcome = update_memory(run_context, MemorySectionName.DECISIONS, ("Use scoped rules.",))

    assert outcome.is_staged
    assert MEMORY_PATH in run_context.deps.staged.files


def test_update_memory_is_refused_after_two_calls_in_one_pass(
    run_context: RunContext[EngineerDependencies],
) -> None:
    outcomes = [
        update_memory(run_context, MemorySectionName.DECISIONS, (f"Line {number}.",))
        for number in range(MEMORY_UPDATES_MAX_COUNT + 1)
    ]

    assert [outcome.is_staged for outcome in outcomes] == [True, True, False]
    assert outcomes[-1].refusal_reason == MEMORY_UPDATES_EXHAUSTED_REASON
