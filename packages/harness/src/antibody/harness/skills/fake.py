from antibody.harness.skills.schema import SkillCandidate


class InMemorySkillRegistry:
    def __init__(self, candidates: tuple[SkillCandidate, ...]) -> None:
        self.candidates = candidates
        self.queries: list[str] = []

    async def search_skills(self, query: str) -> tuple[SkillCandidate, ...]:
        """Return the stored candidates whose name or id contains the query.

        Args:
            query: Text to look for, compared case-insensitively.

        Returns:
            Matching candidates in their stored order.
        """
        self.queries.append(query)
        needle = query.casefold()

        return tuple(
            candidate
            for candidate in self.candidates
            if needle in candidate.name.casefold() or needle in candidate.id.casefold()
        )
