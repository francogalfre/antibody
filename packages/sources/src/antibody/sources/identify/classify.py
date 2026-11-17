from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.sources.candidate.schema import Candidate
from antibody.sources.identify.logins import (
    BOT_LOGIN_SUFFIX,
    CODERABBIT_LOGINS,
    COPILOT_LOGINS,
    GREPTILE_LOGINS,
)

NAMED_BOT_SOURCES = (
    (CODERABBIT_LOGINS, FindingSource.CODERABBIT),
    (GREPTILE_LOGINS, FindingSource.GREPTILE),
    (COPILOT_LOGINS, FindingSource.COPILOT),
)


def normalize_login(login: str) -> str:
    """Lowercase a login and drop the `[bot]` suffix REST uses for apps.

    Args:
        login: An author login.

    Returns:
        The comparable login.
    """
    return login.removesuffix(BOT_LOGIN_SUFFIX).lower()


def classify_source(candidate: Candidate) -> FindingSource:
    """Decide which source a candidate came from.

    Args:
        candidate: A candidate built from raw GitHub data.

    Returns:
        CI for check annotations, the named bot for known reviewers, BOT for other
        bots and HUMAN for everyone else.
    """
    if candidate.origin is FindingOrigin.CHECK_ANNOTATION:
        return FindingSource.CI

    login = normalize_login(candidate.author_login)

    for logins, source in NAMED_BOT_SOURCES:
        if login in logins:
            return source

    return FindingSource.BOT if candidate.is_bot_author else FindingSource.HUMAN
