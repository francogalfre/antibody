from antibody.ai.engineer.schema import PathPolicy
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.schema import Patch

PUBLISHABLE_TIERS = (RiskTier.STANDARD, RiskTier.SENSITIVE)


def are_all_paths_publishable(path_policy: PathPolicy, patch: Patch) -> bool:
    """Check every patch file path against the write allowlist again.

    Args:
        path_policy: The injected write allowlist.
        patch: The approved patch.

    Returns:
        True when every file path is standard or sensitive.
    """
    return all(path_policy.classify_path(file.path) in PUBLISHABLE_TIERS for file in patch.files)


def is_patch_tier_correct(path_policy: PathPolicy, patch: Patch) -> bool:
    """Check that the patch risk tier is the highest tier of its files.

    Args:
        path_policy: The injected write allowlist.
        patch: The approved patch.

    Returns:
        True when the declared tier matches what the files require.
    """
    tiers = {path_policy.classify_path(file.path) for file in patch.files}

    highest_tier = RiskTier.SENSITIVE if RiskTier.SENSITIVE in tiers else RiskTier.STANDARD

    return patch.risk_tier is highest_tier
