from antibody.sources.candidate.schema import Candidate
from antibody.sources.identify.classify import normalize_login
from antibody.sources.relationship.associations import UNRELATED_AUTHOR_ASSOCIATIONS


def is_author_ignored(candidate: Candidate, ignored_authors: tuple[str, ...]) -> bool:
    """Tell whether the configuration asks to ignore the author.

    Args:
        candidate: A candidate.
        ignored_authors: Logins from the configuration, compared case-insensitively.

    Returns:
        True when the author is in the ignored list.
    """
    ignored_logins = {normalize_login(login) for login in ignored_authors}
    return normalize_login(candidate.author_login) in ignored_logins


def is_author_unrelated(candidate: Candidate) -> bool:
    """Tell whether a human author has no relationship with the repository.

    Args:
        candidate: A candidate written by a human.

    Returns:
        True for authors who never contributed, such as NONE or first-time contributors.
    """
    return candidate.author_association in UNRELATED_AUTHOR_ASSOCIATIONS
