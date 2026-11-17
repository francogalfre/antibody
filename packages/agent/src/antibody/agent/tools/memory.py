from pydantic_ai import RunContext

from antibody.agent.tools.schema import AgentDependencies
from antibody.contracts.memory.enums import MemorySectionName


def read_memory_section(
    ctx: RunContext[AgentDependencies], section: MemorySectionName
) -> tuple[str, ...]:
    """Read one section of the repository memory.

    Args:
        ctx: Run context holding the injected dependencies.
        section: Name of the memory section.

    Returns:
        The lines of that section.
    """
    return ctx.deps.memory_reader.read_memory_section(section)
