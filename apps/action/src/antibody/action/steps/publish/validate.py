from pathlib import Path

from antibody.action.adapters.policy import CheckoutPathPolicy
from antibody.action.steps.publish.limits import (
    MEMORY_FILE_PATH,
    PATCH_MAXIMUM_LINES,
    TIER_MISMATCH_REASON,
    TOO_LARGE_REASON,
)
from antibody.action.steps.publish.schema import PatchCheck
from antibody.contracts.patch.schema import Patch
from antibody.harness.allowlist.check import check_path_in_checkout


def count_patch_lines(patch: Patch) -> int:
    """Count the lines a patch writes."""
    return sum(len((file.content or "").splitlines()) for file in patch.files)


def check_patch(
    patch: Patch, checkout_directory: Path, created_workflow_paths: frozenset[str]
) -> PatchCheck:
    """Check every path of a patch against the write allowlist again. Trust nothing claimed.

    A pull request holds one risk tier: every path must have exactly the tier the patch claims.
    The memory file travels with any change, so it is writable but never sets the tier.
    """
    policy = CheckoutPathPolicy(checkout_directory, created_workflow_paths)

    for file in patch.files:
        verdict = check_path_in_checkout(file.path, checkout_directory, created_workflow_paths)

        if not verdict.is_writable:
            reason = f"{file.path} is not writable ({verdict.reason or verdict.tier.value})."
            return PatchCheck(tier=None, refusal_reason=reason)

        if file.path != MEMORY_FILE_PATH and verdict.tier is not patch.risk_tier:
            return PatchCheck(tier=None, refusal_reason=TIER_MISMATCH_REASON)

        content_refusal = policy.find_content_refusal(file.path, file.content)

        if content_refusal is not None:
            return PatchCheck(tier=None, refusal_reason=content_refusal)

    if count_patch_lines(patch) > PATCH_MAXIMUM_LINES:
        return PatchCheck(tier=None, refusal_reason=TOO_LARGE_REASON)

    return PatchCheck(tier=patch.risk_tier, refusal_reason=None)
