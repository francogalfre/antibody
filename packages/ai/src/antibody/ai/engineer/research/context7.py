import httpx
import structlog

from antibody.ai.engineer.research.hosts import LIBRARY_CONTEXT_URL, LIBRARY_SEARCH_URL
from antibody.ai.engineer.research.limits import REQUEST_TIMEOUT_IN_SECONDS, RESPONSE_MAX_BYTES
from antibody.ai.engineer.research.parse import read_first_library_id
from antibody.ai.engineer.research.urls import is_host_allowed

logger = structlog.get_logger()


class Context7Client:
    def __init__(
        self, api_key: str | None, transport: httpx.AsyncBaseTransport | None = None
    ) -> None:
        self.transport = transport
        self.headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}

    async def fetch_documentation(self, library_name: str, topic: str) -> str | None:
        """Search Context7 for a library, then read its documentation about a topic.

        Args:
            library_name: A dependency name from the repository manifests.
            topic: A short topic, already validated.

        Returns:
            The documentation text, or None when there is none or the service does not answer.
        """
        if not is_host_allowed(LIBRARY_SEARCH_URL) or not is_host_allowed(LIBRARY_CONTEXT_URL):
            return None

        try:
            async with httpx.AsyncClient(
                timeout=REQUEST_TIMEOUT_IN_SECONDS,
                follow_redirects=False,
                transport=self.transport,
                headers=self.headers,
            ) as client:
                library_id = await self.find_library_id(client, library_name, topic)

                if library_id is None:
                    return None

                return await self.read_context(client, library_id, topic)

        except httpx.HTTPError as error:
            logger.warning("research.documentation_unavailable", reason=str(error))

            return None

    async def find_library_id(
        self, client: httpx.AsyncClient, library_name: str, topic: str
    ) -> str | None:
        """Resolve a library name to its Context7 id.

        Args:
            client: The open HTTP client.
            library_name: The dependency name.
            topic: The topic, which helps rank matches.

        Returns:
            The id of the best match, or None.
        """
        response = await client.get(
            LIBRARY_SEARCH_URL, params={"libraryName": library_name, "query": topic}
        )

        if not response.is_success or len(response.content) > RESPONSE_MAX_BYTES:
            return None

        return read_first_library_id(response.text)

    async def read_context(
        self, client: httpx.AsyncClient, library_id: str, topic: str
    ) -> str | None:
        """Read the documentation snippets of a library about a topic as text.

        Args:
            client: The open HTTP client.
            library_id: The Context7 library id.
            topic: The topic to read about.

        Returns:
            The text, or None when the service has nothing.
        """
        response = await client.get(
            LIBRARY_CONTEXT_URL, params={"libraryId": library_id, "query": topic, "type": "txt"}
        )

        if not response.is_success or len(response.content) > RESPONSE_MAX_BYTES:
            return None

        return response.text
