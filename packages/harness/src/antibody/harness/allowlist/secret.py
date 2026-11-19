import re

from antibody.harness.allowlist.enums import PathDenialReason
from antibody.harness.allowlist.patterns import FORBIDDEN_PATTERNS

UNREADABLE_REASONS = (
    PathDenialReason.FORBIDDEN_CREDENTIAL,
    PathDenialReason.FORBIDDEN_HOOK,
    PathDenialReason.FORBIDDEN_ANTIBODY_PRIVATE,
)


def is_path_secret(path: str) -> bool:
    """Tell whether a path holds credentials or Antibody private state and must never be read.

    Args:
        path: Path relative to the repository root, with forward slashes.

    Returns:
        True for env files (except `.env.example`), keys, secrets folders, git internals
        and `.antibody/config.yml` or `state.json`.
    """
    folded_path = path.casefold()

    return any(
        re.fullmatch(pattern, folded_path) is not None
        for reason in UNREADABLE_REASONS
        for pattern in FORBIDDEN_PATTERNS[reason]
    )
