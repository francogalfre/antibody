from antibody.action.steps.agent.rank import select_strongest_groups
from antibody.action.testing.builders import build_group
from antibody.contracts.finding.enums import Severity
from antibody.contracts.finding.schema import Interpretation
from antibody.contracts.group.schema import Group


def raise_severity(group: Group, severity: Severity) -> Group:
    findings = tuple(
        finding.model_copy(
            update={
                "interpretation": Interpretation(
                    problem="p", severity=severity, suggested_layer=None
                )
            }
        )
        for finding in group.findings
    )

    return group.model_copy(update={"findings": findings})


def test_a_severe_small_group_comes_before_a_mild_large_one() -> None:
    mild_large = raise_severity(build_group((1, 2, 3, 4, 5)), Severity.LOW)
    severe_small = raise_severity(build_group((11, 12, 13)), Severity.HIGH)

    chosen = select_strongest_groups((mild_large, severe_small), frozenset(), 2)

    assert chosen == (severe_small, mild_large)


def test_equal_severity_is_ordered_by_size() -> None:
    small = build_group((1, 2, 3))
    large = build_group((11, 12, 13, 14))

    chosen = select_strongest_groups((small, large), frozenset(), 1)

    assert chosen == (large,)


def test_seen_groups_are_left_out() -> None:
    group = build_group((1, 2, 3))

    assert select_strongest_groups((group,), frozenset({group.fingerprint}), 3) == ()
