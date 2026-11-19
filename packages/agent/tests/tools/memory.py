import pytest
from pydantic_ai import RunContext
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import RunUsage

from antibody.agent.tools.memory import read_memory, update_memory
from antibody.agent.tools.paths import MEMORY_PATH
from antibody.agent.tools.schema import EngineerDependencies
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
