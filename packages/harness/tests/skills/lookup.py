import httpx
import pytest

from antibody.harness.skills.errors import InvalidSkillQueryError
from antibody.harness.skills.fake import InMemorySkillRegistry
from antibody.harness.skills.lookup import find_trusted_skills, rank_skill_candidates
from antibody.harness.skills.registry import SkillsShRegistry
from antibody.harness.skills.schema import SkillCandidate


def build_candidate(source: str, name: str, install_count: int) -> SkillCandidate:
    return SkillCandidate(
        id=f"{source}/{name}", source=source, name=name, install_count=install_count
    )


def test_candidates_below_the_install_threshold_are_dropped() -> None:
    candidates = (build_candidate("acme/skills", "react", 999),)
    assert rank_skill_candidates(candidates) == ()


def test_candidates_without_a_verifiable_source_are_dropped() -> None:
    candidates = (build_candidate("", "react", 50_000), build_candidate("acme", "react", 50_000))
    assert rank_skill_candidates(candidates) == ()


def test_official_sources_rank_before_more_installed_community_ones() -> None:
    community = build_candidate("acme/skills", "react", 900_000)
    official = build_candidate("vercel-labs/agent-skills", "react", 2_000)
    assert rank_skill_candidates((community, official)) == (official, community)


def test_same_reputation_ranks_by_installs() -> None:
    small = build_candidate("acme/skills", "a", 2_000)
    large = build_candidate("beta/skills", "b", 9_000)
    assert rank_skill_candidates((small, large)) == (large, small)


def test_ranking_keeps_only_the_recommended_count() -> None:
    candidates = tuple(build_candidate("acme/skills", f"s{n}", 2_000 + n) for n in range(9))
    assert len(rank_skill_candidates(candidates)) == 5


async def test_lookup_searches_the_registry_and_ranks() -> None:
    registry = InMemorySkillRegistry(
        (build_candidate("acme/skills", "react-rules", 5_000), build_candidate("a/b", "vue", 9_000))
    )
    found = await find_trusted_skills(registry, "react")
    assert [candidate.name for candidate in found] == ["react-rules"]
    assert registry.queries == ["react"]


async def test_skills_sh_registry_parses_the_search_response() -> None:
    body = (
        '{"query":"react","skills":[{"id":"o/r/s","source":"o/r","skillId":"s",'
        '"name":"s","installs":1234}],"count":1}'
    )

    def respond(request: httpx.Request) -> httpx.Response:
        assert request.url.params["q"] == "react"
        return httpx.Response(200, content=body)

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
        found = await SkillsShRegistry(client).search_skills("react")

    assert found == (build_candidate("o/r", "s", 1234).model_copy(update={"id": "o/r/s"}),)


@pytest.mark.parametrize("query", ["x" * 65, "react;rm", "secret=abc", "a/b", ""])
async def test_unsafe_queries_are_refused_before_any_request(query: str) -> None:
    seen: list[str] = []

    def respond(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(200, content='{"skills":[]}')

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
        with pytest.raises(InvalidSkillQueryError):
            await SkillsShRegistry(client).search_skills(query)
    assert seen == []


async def test_request_uses_the_search_timeout() -> None:
    seen: list[object] = []

    def respond(request: httpx.Request) -> httpx.Response:
        seen.append(request.extensions["timeout"])
        return httpx.Response(200, content='{"skills":[]}')

    async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
        await SkillsShRegistry(client).search_skills("react-1.0 a_b")

    assert seen == [{"connect": 10.0, "read": 10.0, "write": 10.0, "pool": 10.0}]
