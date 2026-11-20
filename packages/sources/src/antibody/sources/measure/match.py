from antibody.contracts.group.schema import Group
from antibody.contracts.state.schema import TrackedRule


def is_group_targeted_by_rule(group: Group, rule: TrackedRule) -> bool:
    """Tell whether a current group is the problem a tracked rule was made for.

    A group's fingerprint changes when new findings join it, so a group also matches when it
    shares any finding with the group the rule was made for.

    Args:
        group: A current group.
        rule: A tracked rule.

    Returns:
        True when the fingerprint is the same or the group shares a finding id with the rule.
    """
    if group.fingerprint == rule.group_fingerprint:
        return True

    targeted_finding_ids = set(rule.finding_ids)

    return any(finding.id in targeted_finding_ids for finding in group.findings)
