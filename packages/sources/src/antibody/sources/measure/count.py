from antibody.contracts.group.schema import Group
from antibody.contracts.state.schema import TrackedRule
from antibody.sources.measure.match import is_group_targeted_by_rule
from antibody.sources.measure.moment import find_effective_moment


def count_findings_after_merge(rule: TrackedRule, groups: tuple[Group, ...]) -> int:
    """Count the findings of the rule's problem that were created after it took effect.

    Args:
        rule: A tracked rule.
        groups: The current groups.

    Returns:
        The number of findings, in groups the rule targets, created after the effective moment.
    """
    effective_moment = find_effective_moment(rule)

    return sum(
        1
        for group in groups
        if is_group_targeted_by_rule(group, rule)
        for finding in group.findings
        if finding.created_at > effective_moment
    )
