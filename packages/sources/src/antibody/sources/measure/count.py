from antibody.contracts.group.schema import Group
from antibody.contracts.state.schema import TrackedRule


def count_findings_after_merge(rule: TrackedRule, groups: tuple[Group, ...]) -> int:
    """Count the findings of the rule's group that were created after the merge.

    Args:
        rule: A tracked rule. Its `created_at` is the moment it took effect.
        groups: The current groups.

    Returns:
        The number of findings in groups with the rule's fingerprint created after that moment.
    """
    return sum(
        1
        for group in groups
        if group.fingerprint == rule.group_fingerprint
        for finding in group.findings
        if finding.created_at > rule.created_at
    )
