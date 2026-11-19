from githubkit import GitHub

from antibody.github.transport.adapter import GitHubKitTransport
from antibody.github.transport.files import GitHubKitFileTransport
from antibody.github.transport.pulls import GitHubKitPullRequestTransport
from antibody.github.transport.silence import silence_library_logging


def build_githubkit_transports(
    token: str,
) -> tuple[GitHubKitTransport, GitHubKitPullRequestTransport, GitHubKitFileTransport]:
    """Build the three githubkit transports that share one authenticated client.

    Args:
        token: A GitHub token or an installation token.

    Returns:
        The general transport, the pull request transport and the file transport.
    """
    silence_library_logging()

    client = GitHub(token, auto_retry=False)

    return (
        GitHubKitTransport(client),
        GitHubKitPullRequestTransport(client),
        GitHubKitFileTransport(client),
    )
