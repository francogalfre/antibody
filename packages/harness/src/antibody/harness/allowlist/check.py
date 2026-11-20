import re
from pathlib import Path

from antibody.contracts.harness.enums import RiskTier
from antibody.harness.allowlist.enums import PathDenialReason
from antibody.harness.allowlist.escape import find_escape_reason, find_symlink_reason
from antibody.harness.allowlist.locations import ANTIBODY_WORKFLOW_FILE, WORKFLOW_FILE
from antibody.harness.allowlist.patterns import FORBIDDEN_PATTERNS, TIER_PATTERNS, TIER_PRECEDENCE
from antibody.harness.allowlist.schema import PathVerdict


def _matches_any_pattern(patterns: tuple[str, ...], text: str) -> bool:
    return any(re.fullmatch(pattern, text) for pattern in patterns)


def _is_created_workflow(path: str, created_workflow_paths: frozenset[str]) -> bool:
    if re.fullmatch(ANTIBODY_WORKFLOW_FILE, path.casefold()) is not None:
        return False

    return path in created_workflow_paths and re.fullmatch(WORKFLOW_FILE, path) is not None


def _find_forbidden_reason(path: str, *, is_created_workflow: bool) -> PathDenialReason | None:
    folded_path = path.casefold()

    for reason, patterns in FORBIDDEN_PATTERNS.items():
        if is_created_workflow and reason == PathDenialReason.FORBIDDEN_WORKFLOW:
            continue

        if _matches_any_pattern(patterns, folded_path):
            return reason

    return None


def _find_tier(path: str) -> RiskTier | None:
    for tier in TIER_PRECEDENCE:
        if _matches_any_pattern(TIER_PATTERNS[tier], path):
            return tier

    return None


def _deny(reason: PathDenialReason) -> PathVerdict:
    return PathVerdict(tier=RiskTier.NEVER, reason=reason)


def check_path(path: str, created_workflow_paths: frozenset[str] = frozenset()) -> PathVerdict:
    """Classify a repository-relative path into a risk tier.

    Escape tricks are rejected first, then never-patterns (matched case-folded, deny
    wins), then the path must match a tier pattern exactly. Report-only and unlisted
    paths are not writable.

    Args:
        path: Path relative to the repository root, with forward slashes.
        created_workflow_paths: Workflow files Antibody created itself. Only these
            workflow files reach the sensitive tier, every other workflow is never.

    Returns:
        A verdict with the tier and, when the path is not writable, the reason.
    """
    escape_reason = find_escape_reason(path)

    if escape_reason is not None:
        return _deny(escape_reason)

    is_created_workflow = _is_created_workflow(path, created_workflow_paths)
    forbidden_reason = _find_forbidden_reason(path, is_created_workflow=is_created_workflow)

    if forbidden_reason is not None:
        return _deny(forbidden_reason)

    if is_created_workflow:
        return PathVerdict(tier=RiskTier.SENSITIVE)

    tier = _find_tier(path)

    if tier is None:
        return _deny(PathDenialReason.NOT_WRITABLE)

    if tier == RiskTier.REPORT_ONLY:
        return PathVerdict(tier=tier, reason=PathDenialReason.REPORT_ONLY)

    return PathVerdict(tier=tier)


def check_path_in_checkout(
    path: str,
    checkout_directory: Path,
    created_workflow_paths: frozenset[str] = frozenset(),
) -> PathVerdict:
    """Run the pure path check, then reject symlinks and escapes on disk.

    The disk check and the later write are separate steps, so a symlink swapped in
    between would be missed. The caller must therefore write without following
    symlinks (for example with O_NOFOLLOW) inside a checkout nothing else modifies.

    Args:
        path: Path relative to the repository root, with forward slashes.
        checkout_directory: Directory the repository is checked out in.
        created_workflow_paths: Workflow files Antibody created itself.

    Returns:
        A verdict with the tier and, when the path is not writable, the reason.
    """
    verdict = check_path(path, created_workflow_paths)

    if verdict.tier == RiskTier.NEVER:
        return verdict

    symlink_reason = find_symlink_reason(path, checkout_directory)

    if symlink_reason is not None:
        return _deny(symlink_reason)

    return verdict
