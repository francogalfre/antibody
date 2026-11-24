DOCUMENTATION_HOST = "context7.com"
REGISTRY_HOSTS = frozenset(
    {
        "registry.npmjs.org",
        "pypi.org",
        "crates.io",
        "proxy.golang.org",
        "search.maven.org",
        "rubygems.org",
        "repo.packagist.org",
        "api.nuget.org",
    }
)
ALLOWED_HOSTS = REGISTRY_HOSTS | {DOCUMENTATION_HOST}
LIBRARY_SEARCH_URL = f"https://{DOCUMENTATION_HOST}/api/v2/libs/search"
LIBRARY_CONTEXT_URL = f"https://{DOCUMENTATION_HOST}/api/v2/context"
CRATES_USER_AGENT = "antibody-version-lookup"
