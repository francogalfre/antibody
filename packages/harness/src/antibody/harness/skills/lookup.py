from antibody.harness.skills.limits import (
    MAXIMUM_RECOMMENDED_SKILL_COUNT,
    MINIMUM_TRUSTED_INSTALL_COUNT,
    OFFICIAL_SOURCE_OWNERS,
)
from antibody.harness.skills.schema import SkillCandidate, SkillRegistry


def _is_official_source(candidate: SkillCandidate) -> bool:
    return candidate.source.split("/", maxsplit=1)[0].casefold() in OFFICIAL_SOURCE_OWNERS


def _has_verifiable_source(candidate: SkillCandidate) -> bool:
    owner, separator, repository = candidate.source.partition("/")
    return bool(owner) and separator == "/" and bool(repository)


def rank_skill_candidates(candidates: tuple[SkillCandidate, ...]) -> tuple[SkillCandidate, ...]:
    """Keep trusted candidates and order them, official sources first, then by installs.

    Args:
        candidates: Candidates returned by a registry.

    Returns:
        At most the recommended count of candidates with a verifiable source and at least
        the minimum install count.
    """
    trusted = [
        candidate
        for candidate in candidates
        if _has_verifiable_source(candidate)
        and candidate.install_count >= MINIMUM_TRUSTED_INSTALL_COUNT
    ]
    trusted.sort(key=lambda candidate: (_is_official_source(candidate), candidate.install_count))
    trusted.reverse()

    return tuple(trusted[:MAXIMUM_RECOMMENDED_SKILL_COUNT])


async def find_trusted_skills(registry: SkillRegistry, topic: str) -> tuple[SkillCandidate, ...]:
    """Search a registry for a topic and return the candidates that pass verification.

    Args:
        registry: Skill registry to search.
        topic: Topic the skill must cover.

    Returns:
        Ranked, trusted candidates. Empty when nothing is verifiable.
    """
    return rank_skill_candidates(await registry.search_skills(topic))
