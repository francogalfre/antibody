from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.group.enums import FailureCause
from antibody.contracts.group.schema import Group, HarnessCoverage
from antibody.sources.cause.folder import find_instruction_scope, is_scope_far_from_findings
from antibody.sources.cause.messages import (
    IGNORED_REASON,
    MISPLACED_REASON,
    MISSING_REASON,
    UNDETERMINED_REASON,
    VERIFICATION_REASON,
)
from antibody.sources.cause.patterns import VERIFICATION_CHECK_PATTERN
from antibody.sources.cause.schema import FailureCauseHint


def is_group_a_recurring_check(group: Group) -> bool:
    """Tell whether a group is test or lint failures from continuous integration.

    Args:
        group: A group.

    Returns:
        True when every finding is a CI failure of a check named like a test or a linter.
    """
    return all(
        finding.source is FindingSource.CI
        and VERIFICATION_CHECK_PATTERN.search(finding.author_login) is not None
        for finding in group.findings
    )


def is_coverage_far_from_findings(group: Group, prose: tuple[HarnessCoverage, ...]) -> bool:
    """Tell whether every prose instruction is scoped away from where the findings are.

    Args:
        group: A group.
        prose: Its coverage that is not enforced configuration.

    Returns:
        True when every instruction is scoped to a folder most findings are outside of.
    """
    scopes = tuple(find_instruction_scope(coverage.path) for coverage in prose)

    return all(
        scope is not None and is_scope_far_from_findings(scope, group.findings) for scope in scopes
    )


def build_hint(group: Group, cause: FailureCause, reason: str) -> FailureCauseHint:
    """Wrap a cause and its fixed sentence as a hint for a group.

    Args:
        group: The group the hint is about.
        cause: The guessed cause.
        reason: The fixed sentence that explains it.

    Returns:
        The hint.
    """
    return FailureCauseHint(group_id=group.id, cause=cause, reason=reason)


def guess_failure_cause(group: Group) -> FailureCauseHint:
    """Make a first guess of why a problem keeps coming back, with no model call.

    Args:
        group: A group with its harness coverage filled.

    Returns:
        Missing verification for recurring test or lint failures, missing convention when
        nothing covers the problem, misplaced instruction when only far instructions do,
        ignored instruction when a nearby one does, undetermined otherwise.
    """
    if is_group_a_recurring_check(group):
        return build_hint(group, FailureCause.MISSING_VERIFICATION, VERIFICATION_REASON)

    if not group.harness_coverage:
        return build_hint(group, FailureCause.MISSING_CONVENTION, MISSING_REASON)

    prose = tuple(coverage for coverage in group.harness_coverage if not coverage.is_enforced)

    if not prose:
        return build_hint(group, FailureCause.UNDETERMINED, UNDETERMINED_REASON)

    if is_coverage_far_from_findings(group, prose):
        return build_hint(group, FailureCause.MISPLACED_INSTRUCTION, MISPLACED_REASON)

    return build_hint(group, FailureCause.IGNORED_INSTRUCTION, IGNORED_REASON)
