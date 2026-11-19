MINIMUM_TRUSTED_INSTALL_COUNT = 1_000
MAXIMUM_RECOMMENDED_SKILL_COUNT = 5
SEARCH_RESULT_LIMIT = 20
SEARCH_TIMEOUT_IN_SECONDS = 10.0
SEARCH_URL = "https://skills.sh/api/search"
OFFICIAL_SOURCE_OWNERS: frozenset[str] = frozenset(
    {"anthropics", "vercel-labs", "vercel", "microsoft", "google", "github", "openai"}
)
MAXIMUM_QUERY_LENGTH = 64
QUERY_ALLOWED_PATTERN = r"[A-Za-z0-9 _.-]+"
