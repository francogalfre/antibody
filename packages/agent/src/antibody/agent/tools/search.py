from pydantic_ai import RunContext

from antibody.agent.tools.schema import AgentDependencies, SkillCandidate


async def search_skills(
    ctx: RunContext[AgentDependencies], query: str
) -> tuple[SkillCandidate, ...]:
    """Search skills.sh for skills that cover a topic.

    Args:
        ctx: Run context holding the injected dependencies.
        query: Topic words to search for.

    Returns:
        Candidates with their source, publisher and install count, to verify before installing.
    """
    return await ctx.deps.skill_registry.search_skills(query)
