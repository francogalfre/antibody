import re

import httpx

from antibody.harness.skills.errors import InvalidSkillQueryError
from antibody.harness.skills.limits import (
    MAXIMUM_QUERY_LENGTH,
    QUERY_ALLOWED_PATTERN,
    SEARCH_RESULT_LIMIT,
    SEARCH_TIMEOUT_IN_SECONDS,
    SEARCH_URL,
)
from antibody.harness.skills.schema import SkillCandidate, SkillsShSearchResponse


def _ensure_query_is_safe(query: str) -> None:
    if len(query) > MAXIMUM_QUERY_LENGTH:
        message = f"Skill query is longer than {MAXIMUM_QUERY_LENGTH} characters"
        raise InvalidSkillQueryError(message)

    if re.fullmatch(QUERY_ALLOWED_PATTERN, query) is None:
        message = "Skill query has characters outside letters, digits, space, underscore, dot, dash"
        raise InvalidSkillQueryError(message)


class SkillsShRegistry:
    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    async def search_skills(self, query: str) -> tuple[SkillCandidate, ...]:
        """Search skills.sh for skills matching a query.

        Args:
            query: Free text topic, at least two characters.

        Returns:
            Candidates with their install counts, in the order skills.sh returned them.

        Raises:
            InvalidSkillQueryError: When the query is too long or has unsafe characters.
            httpx.HTTPStatusError: When skills.sh answers with an error status.
        """
        _ensure_query_is_safe(query)
        response = await self._client.get(
            SEARCH_URL,
            params={"q": query, "limit": SEARCH_RESULT_LIMIT},
            timeout=SEARCH_TIMEOUT_IN_SECONDS,
        )
        response.raise_for_status()
        parsed = SkillsShSearchResponse.model_validate_json(response.content)

        return tuple(
            SkillCandidate(
                id=skill.id, source=skill.source, name=skill.name, install_count=skill.installs
            )
            for skill in parsed.skills
        )
