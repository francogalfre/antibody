from pathlib import Path

from antibody.action.steps.publish.limits import (
    PATCH_MAXIMUM_LINES,
    TIER_MISMATCH_REASON,
    TOO_LARGE_REASON,
)
from antibody.action.steps.publish.schema import PatchCheck
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import Patch
from antibody.harness.allowlist.check import check_path_in_checkout


def count_patch_lines(patch: Patch) -> int:
    """Count the lines a patch writes."""
    return sum(len((file.content or "").splitlines()) for file in patch.files)


def find_actual_tier(tiers: list[RiskTier]) -> RiskTier:
    """A patch is sensitive when any of its paths is, whatever the agent claimed."""
    return RiskTier.SENSITIVE if RiskTier.SENSITIVE in tiers else RiskTier.STANDARD


def check_patch(
    patch: Patch, checkout_directory: Path, created_workflow_paths: frozenset[str]
) -> PatchCheck:
    """Check every path of a patch against the write allowlist again. Trust nothing claimed."""
    tiers: list[RiskTier] = []

    for file in patch.files:
        verdict = check_path_in_checkout(file.path, checkout_directory, created_workflow_paths)

        if not verdict.is_writable:
            reason = f"{file.path} is not writable ({verdict.reason or verdict.tier.value})."
            return PatchCheck(tier=None, refusal_reason=reason)

        tiers.append(verdict.tier)

    actual_tier = find_actual_tier(tiers)

    if actual_tier is not patch.risk_tier:
        return PatchCheck(tier=None, refusal_reason=TIER_MISMATCH_REASON)

    if count_patch_lines(patch) > PATCH_MAXIMUM_LINES:
        return PatchCheck(tier=None, refusal_reason=TOO_LARGE_REASON)

    return PatchCheck(tier=actual_tier, refusal_reason=None)
