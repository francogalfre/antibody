from antibody.ai.engineer.limits import WRITABLE_SUGGESTIONS_MAX_COUNT
from antibody.ai.engineer.messages import NO_WRITABLE_SUGGESTION_TEXT, WRITABLE_SUGGESTION_TEXT
from antibody.ai.engineer.schema import EngineerDependencies
from antibody.contracts.harness.enums import RiskTier

UNWRITABLE_TIERS = frozenset({RiskTier.NEVER, RiskTier.REPORT_ONLY})


def find_writable_paths(dependencies: EngineerDependencies) -> list[str]:
    """Find existing harness files the write allowlist accepts.

    Args:
        dependencies: The run dependencies holding the case file and the path policy.

    Returns:
        Up to the suggestion cap of paths, in the order of the case file.
    """
    policy = dependencies.path_policy
    paths = [
        file.path
        for file in dependencies.case_file.harness_files
        if policy.classify_path(file.path) not in UNWRITABLE_TIERS
    ]

    return paths[:WRITABLE_SUGGESTIONS_MAX_COUNT]


def render_writable_suggestions(dependencies: EngineerDependencies) -> str:
    """Say which files the engineer may write instead of a refused one.

    Args:
        dependencies: The run dependencies holding the case file and the path policy.

    Returns:
        A fixed sentence that names the writable files, or says that none exists.
    """
    paths = find_writable_paths(dependencies)

    if not paths:
        return NO_WRITABLE_SUGGESTION_TEXT

    return WRITABLE_SUGGESTION_TEXT.format(paths=", ".join(paths))
