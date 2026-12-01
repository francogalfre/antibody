from urllib.parse import quote, urlencode, urlparse

from antibody.ai.engineer.research.enums import Ecosystem
from antibody.ai.engineer.research.hosts import ALLOWED_HOSTS
from antibody.ai.engineer.research.patterns import UPPERCASE_PATTERN

MAVEN_SEARCH_URL = "https://search.maven.org/solrsearch/select"
COORDINATE_SEPARATOR = ":"


def escape_go_module_path(module_path: str) -> str:
    """Escape capital letters the way the Go module proxy expects.

    Args:
        module_path: A Go module path.

    Returns:
        The path with each capital letter written as an exclamation mark and a lowercase letter.
    """
    return UPPERCASE_PATTERN.sub(lambda match: f"!{match.group(0).lower()}", module_path)


def build_maven_url(package_name: str) -> str | None:
    """Build the Maven Central search address of a group and artifact pair.

    Args:
        package_name: A name written as group:artifact.

    Returns:
        The address, or None when the name has no group and artifact.
    """
    group, separator, artifact = package_name.partition(COORDINATE_SEPARATOR)

    if not separator or not group or not artifact:
        return None

    query = f'g:"{group}" AND a:"{artifact}"'

    return f"{MAVEN_SEARCH_URL}?{urlencode({'q': query, 'rows': 1, 'wt': 'json'})}"


def build_registry_url(ecosystem: Ecosystem, package_name: str) -> str | None:
    """Build the public registry address that names the latest version of a package.

    Args:
        ecosystem: The package ecosystem.
        package_name: A dependency name from the repository manifests.

    Returns:
        The address on a fixed registry host, or None when the name does not fit the ecosystem.
    """
    name = quote(package_name, safe="@")
    path_name = quote(package_name, safe="")

    urls = {
        Ecosystem.NPM: f"https://registry.npmjs.org/{name}/latest",
        Ecosystem.PYPI: f"https://pypi.org/pypi/{path_name}/json",
        Ecosystem.CRATES: f"https://crates.io/api/v1/crates/{path_name}",
        Ecosystem.GO: (
            f"https://proxy.golang.org/{quote(escape_go_module_path(package_name), safe='/!')}"
            "/@latest"
        ),
        Ecosystem.RUBYGEMS: f"https://rubygems.org/api/v1/gems/{path_name}.json",
        Ecosystem.PACKAGIST: f"https://repo.packagist.org/p2/{quote(package_name, safe='/')}.json",
        Ecosystem.NUGET: (f"https://api.nuget.org/v3-flatcontainer/{path_name.lower()}/index.json"),
    }

    if ecosystem is Ecosystem.MAVEN:
        return build_maven_url(package_name)

    return urls[ecosystem]


def is_host_allowed(url: str) -> bool:
    """Tell whether an address points at one of the fixed hosts.

    Args:
        url: The address about to be requested.

    Returns:
        True when its scheme is https and its host is on the fixed list.
    """
    parsed = urlparse(url)

    return parsed.scheme == "https" and parsed.hostname in ALLOWED_HOSTS
