import re

from antibody.action.steps.publish.limits import (
    BRANCH_PREFIX,
    BRANCH_SLUG_MAX_LENGTH,
    SENSITIVE_BRANCH_SUFFIX,
    UPKEEP_BRANCH_SLUG,
    VACCINE_BRANCH_SLUG,
)
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import RunMode
from antibody.contracts.patch.schema import Patch

NON_SLUG_PATTERN = re.compile(r"[^a-z0-9]+")


def slugify_title(title: str) -> str:
    """Turn a title into lowercase words joined by hyphens."""
    slug = NON_SLUG_PATTERN.sub("-", title.casefold()).strip("-")

    return slug[:BRANCH_SLUG_MAX_LENGTH].strip("-")


def build_branch_name(patch: Patch) -> str:
    """Name the branch `antibody/<topic>`, with a fixed topic for the vaccine and upkeep."""
    is_sensitive = patch.risk_tier is RiskTier.SENSITIVE
    suffix = SENSITIVE_BRANCH_SUFFIX if is_sensitive else ""

    if patch.mode is RunMode.INITIAL_VACCINE:
        return f"{BRANCH_PREFIX}{VACCINE_BRANCH_SLUG}{suffix}"

    if patch.mode is RunMode.UPKEEP:
        return f"{BRANCH_PREFIX}{UPKEEP_BRANCH_SLUG}{suffix}"

    return f"{BRANCH_PREFIX}{slugify_title(patch.title) or 'improvement'}"
