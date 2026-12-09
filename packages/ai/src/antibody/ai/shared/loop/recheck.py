from antibody.ai.engineer.change import find_change_problem
from antibody.ai.engineer.paths import MEMORY_PATH
from antibody.ai.engineer.schema import PathPolicy
from antibody.ai.shared.cause.check import find_cause_contradiction
from antibody.ai.shared.dead.check import find_dead_change_reason
from antibody.ai.shared.loop.directory import is_antibody_directory_write
from antibody.ai.shared.loop.memory import find_memory_damage
from antibody.ai.shared.loop.missing import find_missing_reference_reason
from antibody.ai.shared.loop.reasons import (
    ANTIBODY_DIRECTORY_DROP_REASON,
    EM_DASH_DROP_REASON,
    FORBIDDEN_PATH_DROP_REASON,
    TIER_MISMATCH_DROP_REASON,
)
from antibody.ai.shared.loop.schema import CaseOutcome, CaseRunInput, PatchDropped, PatchReady
from antibody.ai.shared.safety.dash import contains_em_dash
from antibody.ai.shared.syntax.check import find_syntax_problems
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


def find_content_refusal(path_policy: PathPolicy, patch: Patch) -> str | None:
    """Find the first file whose proposed content the policy refuses.

    Args:
        path_policy: The injected write allowlist.
        patch: The approved patch.

    Returns:
        A fixed refusal sentence, or None when every file content is allowed.
    """
    for file in patch.files:
        refusal = path_policy.find_content_refusal(file.path, file.content)

        if refusal is not None:
            return refusal

    return None


def find_change_refusal(run_input: CaseRunInput, patch: Patch) -> str | None:
    """Find the first file that is a no-op or a whole rewrite of the file it replaces.

    Args:
        run_input: The case run wiring, which reads the current files.
        patch: The patch to check.

    Returns:
        A sentence naming the path and the problem, or None when every file is a real edit.
    """
    reader = run_input.dependencies.repository_reader

    for file in patch.files:
        if file.path == MEMORY_PATH:
            continue

        problem = find_change_problem(reader.read_file(file.path), file)

        if problem is not None:
            return f"{file.path}: {problem}"

    return None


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


def find_meaning_problem(run_input: CaseRunInput, patch: Patch) -> str | None:
    """Find the first memory or failure cause problem of a patch.

    Args:
        run_input: The case run wiring.
        patch: The patch to check.

    Returns:
        A fixed sentence, or None when the memory is safe and the rung fits the cause.
    """
    memory_damage = find_memory_damage(run_input.dependencies.case_file.memory, patch)

    return memory_damage or find_cause_contradiction(patch.failure_cause, patch.rung)


def find_structure_problem(run_input: CaseRunInput, patch: Patch) -> str | None:
    """Find the first problem with where the patch writes and what it changes in the files.

    Args:
        run_input: The case run wiring.
        patch: The patch to check.

    Returns:
        A fixed sentence, or None when the paths, the files and the tier are allowed.
    """
    path_policy = run_input.dependencies.path_policy

    if not are_all_paths_publishable(path_policy, patch):
        return FORBIDDEN_PATH_DROP_REASON

    if is_antibody_directory_write(patch):
        return ANTIBODY_DIRECTORY_DROP_REASON

    if any(contains_em_dash(file.content or "") for file in patch.files):
        return EM_DASH_DROP_REASON

    file_refusal = find_content_refusal(path_policy, patch) or find_change_refusal(run_input, patch)

    if file_refusal is not None:
        return file_refusal

    if not is_patch_tier_correct(path_policy, patch):
        return TIER_MISMATCH_DROP_REASON

    return None


def recheck_patch(run_input: CaseRunInput, patch: Patch) -> CaseOutcome:
    """Check a patch against the allowlist, its paths, the memory, its failure cause and its syntax.

    No repository code runs here.

    Args:
        run_input: The case run wiring.
        patch: The patch to check.

    Returns:
        The ready patch, or a drop with fixed sentences the engineer can act on.
    """
    structure_problem = find_structure_problem(run_input, patch)

    if structure_problem is not None:
        return PatchDropped(reasons=(structure_problem,))

    reader = run_input.dependencies.repository_reader
    missing_reference_reason = find_missing_reference_reason(reader, patch)

    if missing_reference_reason is not None:
        return PatchDropped(reasons=(missing_reference_reason,))

    dead_reason = find_dead_change_reason(reader, patch)

    if dead_reason is not None:
        return PatchDropped(reasons=(dead_reason,))

    meaning_problem = find_meaning_problem(run_input, patch)

    if meaning_problem is not None:
        return PatchDropped(reasons=(meaning_problem,))

    syntax_problems = find_syntax_problems(patch)

    if syntax_problems:
        return PatchDropped(reasons=syntax_problems)

    return PatchReady(patch=patch)
