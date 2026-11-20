from datetime import datetime

from antibody.contracts.group.schema import Group
from antibody.contracts.report.schema import AntibodyMeasurement
from antibody.contracts.state.schema import TrackedRule
from antibody.sources.measure.count import count_findings_after_merge
from antibody.sources.measure.decide import decide_effect
from antibody.sources.measure.moment import find_effective_moment


def measure_rule(
    rule: TrackedRule, groups: tuple[Group, ...], now: datetime
) -> AntibodyMeasurement:
    """Measure the effect of one tracked rule.

    Args:
        rule: The tracked rule.
        groups: The current groups.
        now: The current time.

    Returns:
        The measurement with the effect and the before and after counts.
    """
    findings_after_count = count_findings_after_merge(rule, groups)
    days_since_merge = (now - find_effective_moment(rule)).days

    return AntibodyMeasurement(
        path=rule.path,
        group_fingerprint=rule.group_fingerprint,
        effect=decide_effect(findings_after_count, days_since_merge),
        findings_before_count=rule.findings_before_count,
        findings_after_count=findings_after_count,
    )


def measure_rules(
    rules: tuple[TrackedRule, ...], groups: tuple[Group, ...], now: datetime
) -> tuple[AntibodyMeasurement, ...]:
    """Measure every tracked rule.

    Args:
        rules: The tracked rules from state.
        groups: The current groups.
        now: The current time.

    Returns:
        One measurement per rule, in the same order.
    """
    return tuple(measure_rule(rule, groups, now) for rule in rules)
