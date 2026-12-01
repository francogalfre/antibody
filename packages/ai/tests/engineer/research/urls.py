import httpx

from antibody.ai.engineer.research.context7 import Context7Client
from antibody.ai.engineer.research.enums import Ecosystem
from antibody.ai.engineer.research.parse import read_latest_version
from antibody.ai.engineer.research.registry import HttpRegistryClient
from antibody.ai.engineer.research.urls import build_registry_url, is_host_allowed


def test_every_ecosystem_builds_an_address_on_a_fixed_host() -> None:
    for ecosystem in Ecosystem:
        name = "group:artifact" if ecosystem is Ecosystem.MAVEN else "Some/Name"
        url = build_registry_url(ecosystem, name)

        assert url is not None
        assert is_host_allowed(url)


def test_scoped_npm_names_and_go_capitals_are_escaped() -> None:
    assert build_registry_url(Ecosystem.NPM, "@scope/pkg") == (
        "https://registry.npmjs.org/@scope%2Fpkg/latest"
    )
    assert build_registry_url(Ecosystem.GO, "github.com/BurntSushi/toml") == (
        "https://proxy.golang.org/github.com/!burnt!sushi/toml/@latest"
    )


def test_a_maven_name_without_a_group_has_no_address() -> None:
    assert build_registry_url(Ecosystem.MAVEN, "artifact") is None


def test_other_hosts_and_schemes_are_not_allowed() -> None:
    assert not is_host_allowed("https://evil.example/x")
    assert not is_host_allowed("http://pypi.org/pypi/x/json")
    assert not is_host_allowed("https://pypi.org.evil.example/x")


def test_registry_bodies_parse_to_the_latest_stable_version() -> None:
    nuget_body = '{"versions": ["1.0.0", "2.0.0", "3.0.0-beta"]}'
    packagist_body = '{"packages": {"a/b": [{"version": "v3.0.0-rc1"}, {"version": "v2.1.0"}]}}'

    assert read_latest_version(Ecosystem.NPM, '{"version": "1.2.3"}') == "1.2.3"
    assert read_latest_version(Ecosystem.PYPI, '{"info": {"version": "2.0"}}') == "2.0"
    assert read_latest_version(Ecosystem.GO, '{"Version": "v1.9.0"}') == "v1.9.0"
    assert read_latest_version(Ecosystem.NUGET, nuget_body) == "2.0.0"
    assert read_latest_version(Ecosystem.PACKAGIST, packagist_body) == "v2.1.0"
    assert read_latest_version(Ecosystem.NPM, "not json") is None


async def test_the_registry_client_reads_the_answer_of_a_fixed_host() -> None:
    seen: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))

        return httpx.Response(200, json={"version": "4.5.6"})

    client = HttpRegistryClient(httpx.MockTransport(answer))

    assert await client.fetch_latest_version(Ecosystem.NPM, "react") == "4.5.6"
    assert seen == ["https://registry.npmjs.org/react/latest"]


async def test_the_registry_client_gives_none_on_errors() -> None:
    client = HttpRegistryClient(httpx.MockTransport(lambda _: httpx.Response(500)))

    assert await client.fetch_latest_version(Ecosystem.NPM, "react") is None


async def test_context7_searches_then_reads_with_the_injected_key() -> None:
    seen: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(request)

        if request.url.path.endswith("/libs/search"):
            return httpx.Response(200, json={"results": [{"id": "/facebook/react"}]})

        return httpx.Response(200, text="documentation text")

    client = Context7Client("ctx7sk-test", httpx.MockTransport(answer))

    assert await client.fetch_documentation("react", "hooks") == "documentation text"
    assert [request.url.path for request in seen] == ["/api/v2/libs/search", "/api/v2/context"]
    assert all(request.headers["Authorization"] == "Bearer ctx7sk-test" for request in seen)
