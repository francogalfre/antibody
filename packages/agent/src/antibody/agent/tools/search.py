from pydantic_ai import RunContext

from antibody.agent.tools.messages import EMPTY_SKILL_QUERY_REASON
from antibody.agent.tools.query import normalize_skill_query
from antibody.agent.tools.schema import AgentDependencies, SkillSearchOutcome


async def search_skills(
    run_context: RunContext[AgentDependencies], query: str
) -> SkillSearchOutcome:
    """Search skills.sh for skills that cover a topic.

    Args:
        run_context: Run context holding the injected dependencies.
        query: A few topic words to search for, never case text.

    Returns:
        Candidates with their source, publisher and install count, to verify before installing,
        or a refusal reason when the query has no searchable words.
    """
    safe_query = normalize_skill_query(query)

    if not safe_query:
        return SkillSearchOutcome(candidates=(), refusal_reason=EMPTY_SKILL_QUERY_REASON)

    candidates = await run_context.deps.skill_registry.search_skills(safe_query)

    return SkillSearchOutcome(candidates=candidates, refusal_reason=None)
