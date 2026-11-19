from githubkit import GitHub

from antibody.github.transport.adapter import GitHubKitTransport
from antibody.github.transport.files import GitHubKitFileTransport
from antibody.github.transport.pulls import GitHubKitPullRequestTransport


def build_githubkit_transports(
    token: str,
) -> tuple[GitHubKitTransport, GitHubKitPullRequestTransport, GitHubKitFileTransport]:
    """Build the three githubkit transports that share one authenticated client.

    Args:
        token: A GitHub token or an installation token.

    Returns:
        The general transport, the pull request transport and the file transport.
    """
    client = GitHub(token)

    return (
        GitHubKitTransport(client),
        GitHubKitPullRequestTransport(client),
        GitHubKitFileTransport(client),
    )
