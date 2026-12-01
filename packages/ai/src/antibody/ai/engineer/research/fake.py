from antibody.ai.engineer.research.enums import Ecosystem


class FakeDocumentationClient:
    def __init__(self, text: str | None) -> None:
        self.text = text
        self.requests: list[tuple[str, str]] = []

    async def fetch_documentation(self, library_name: str, topic: str) -> str | None:
        """Record the request and return the stored text."""
        self.requests.append((library_name, topic))

        return self.text


class FakeRegistryClient:
    def __init__(self, version: str | None) -> None:
        self.version = version
        self.requests: list[tuple[Ecosystem, str]] = []

    async def fetch_latest_version(self, ecosystem: Ecosystem, package_name: str) -> str | None:
        """Record the request and return the stored version."""
        self.requests.append((ecosystem, package_name))

        return self.version
