import httpx
import structlog

from antibody.ai.engineer.research.enums import Ecosystem
from antibody.ai.engineer.research.hosts import CRATES_USER_AGENT
from antibody.ai.engineer.research.limits import REQUEST_TIMEOUT_IN_SECONDS, RESPONSE_MAX_BYTES
from antibody.ai.engineer.research.parse import read_latest_version
from antibody.ai.engineer.research.urls import build_registry_url, is_host_allowed

logger = structlog.get_logger()


class HttpRegistryClient:
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.transport = transport

    async def fetch_latest_version(self, ecosystem: Ecosystem, package_name: str) -> str | None:
        """Ask the public registry of an ecosystem for the latest version of a package.

        Args:
            ecosystem: The package ecosystem.
            package_name: A dependency name from the repository manifests.

        Returns:
            The latest version, or None when the registry has none or does not answer.
        """
        url = build_registry_url(ecosystem, package_name)

        if url is None or not is_host_allowed(url):
            return None

        try:
            async with httpx.AsyncClient(
                timeout=REQUEST_TIMEOUT_IN_SECONDS,
                follow_redirects=False,
                transport=self.transport,
                headers={"User-Agent": CRATES_USER_AGENT},
            ) as client:
                response = await client.get(url)

        except httpx.HTTPError as error:
            logger.warning("research.registry_unavailable", ecosystem=ecosystem.value)
            logger.debug("research.registry_error", reason=str(error))

            return None

        if not response.is_success or len(response.content) > RESPONSE_MAX_BYTES:
            return None

        return read_latest_version(ecosystem, response.text)
