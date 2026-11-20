import hashlib

IDENTIFIER_LENGTH_IN_CHARACTERS = 16


def compute_finding_id(repository: str, node_id: str) -> str:
    """Compute a stable finding id from where the text came from.

    Args:
        repository: The repository as `owner/name`.
        node_id: The GitHub node id of the comment, review or check annotation.

    Returns:
        A short hexadecimal id that never changes for the same source text.
    """
    digest = hashlib.sha256(f"{repository}:{node_id}".encode()).hexdigest()
    return digest[:IDENTIFIER_LENGTH_IN_CHARACTERS]


def compute_group_fingerprint(finding_ids: tuple[str, ...]) -> str:
    """Compute the stable fingerprint of a set of findings.

    Args:
        finding_ids: The ids of the findings in a group, in any order.

    Returns:
        A hexadecimal hash of the sorted ids.
    """
    return hashlib.sha256("\n".join(sorted(finding_ids)).encode()).hexdigest()
