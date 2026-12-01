from antibody.ai.memory.state.limits import MAXIMUM_TRACKED_RULES
from antibody.contracts.report.schema import AntibodyMeasurement
from antibody.contracts.state.schema import StateFile, TrackedRule


def track_rule(state: StateFile, rule: TrackedRule) -> StateFile:
    """Start tracking a rule, replacing an earlier entry for the same path and group.

    Args:
        state: Current state.
        rule: The rule with its rung, pull request url and pending effect.

    Returns:
        A new state bounded to the newest `MAXIMUM_TRACKED_RULES`.
    """
    others = tuple(
        tracked
        for tracked in state.tracked_rules
        if (tracked.path, tracked.group_fingerprint) != (rule.path, rule.group_fingerprint)
    )

    return state.model_copy(update={"tracked_rules": (*others, rule)[-MAXIMUM_TRACKED_RULES:]})


def apply_measurement(rule: TrackedRule, measurement: AntibodyMeasurement) -> TrackedRule:
    """Write a measured effect and after count onto a tracked rule.

    Args:
        rule: The tracked rule.
        measurement: Its measurement.

    Returns:
        A copy of the rule with the effect and the after count set.
    """
    return rule.model_copy(
        update={
            "effect": measurement.effect,
            "findings_after_count": measurement.findings_after_count,
        }
    )


def apply_measurements(
    state: StateFile, measurements: tuple[AntibodyMeasurement, ...]
) -> StateFile:
    """Write measured effects onto the tracked rules.

    Args:
        state: Current state.
        measurements: Measurements keyed by path and group fingerprint.

    Returns:
        A new state. Rules without a measurement stay as they were.
    """
    by_key = {(item.path, item.group_fingerprint): item for item in measurements}

    rules = tuple(
        apply_measurement(rule, by_key[(rule.path, rule.group_fingerprint)])
        if (rule.path, rule.group_fingerprint) in by_key
        else rule
        for rule in state.tracked_rules
    )

    return state.model_copy(update={"tracked_rules": rules})
