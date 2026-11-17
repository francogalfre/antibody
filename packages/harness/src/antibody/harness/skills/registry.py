import httpx

from antibody.harness.skills.limits import SEARCH_RESULT_LIMIT, SEARCH_URL
from antibody.harness.skills.schema import SkillCandidate, SkillsShSearchResponse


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
            httpx.HTTPStatusError: When skills.sh answers with an error status.
        """
        response = await self._client.get(
            SEARCH_URL, params={"q": query, "limit": SEARCH_RESULT_LIMIT}
        )
        response.raise_for_status()
        parsed = SkillsShSearchResponse.model_validate_json(response.content)
        return tuple(
            SkillCandidate(
                id=skill.id, source=skill.source, name=skill.name, install_count=skill.installs
            )
            for skill in parsed.skills
        )
