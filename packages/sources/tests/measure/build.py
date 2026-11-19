from datetime import UTC, datetime

from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.contracts.state.enums import AntibodyEffect
from antibody.contracts.state.schema import TrackedRule
from antibody.sources.measure.build import measure_rules
from antibody.sources.measure.decide import decide_effect

MERGE_DATE = datetime(2026, 10, 1, tzinfo=UTC)


def build_rule() -> TrackedRule:
    return TrackedRule(
        path=".agents/rules/cart.md",
        group_fingerprint="fingerprint-one",
        created_at=MERGE_DATE,
        findings_before_count=5,
        findings_after_count=None,
    )


def build_group(finding_days: tuple[int, ...]) -> Group:
    findings = tuple(
        Finding(
            id=f"finding-{day}",
            source=FindingSource.HUMAN,
            origin=FindingOrigin.REVIEW_THREAD,
            repository="acme/widgets",
            pull_request_number=day,
            author_login="maintainer-one",
            body="Body.",
            path=None,
            line=None,
            url=f"https://github.com/acme/widgets/pull/{day}#r1",
            created_at=datetime(2026, 10, day, tzinfo=UTC),
        )
        for day in finding_days
    )

    return Group(
        id="group-one",
        fingerprint="fingerprint-one",
        label="Label",
        findings=findings,
        pull_request_count=len(findings),
    )


def test_findings_that_continue_past_the_threshold_make_the_rule_ineffective() -> None:
    assert decide_effect(findings_after_count=2, days_since_merge=3) == AntibodyEffect.INEFFECTIVE


def test_silence_after_enough_days_makes_the_rule_effective() -> None:
    assert decide_effect(findings_after_count=0, days_since_merge=30) == AntibodyEffect.EFFECTIVE


def test_too_little_time_keeps_the_rule_pending() -> None:
    assert decide_effect(findings_after_count=1, days_since_merge=3) == AntibodyEffect.PENDING


def test_measurement_counts_only_findings_created_after_the_merge() -> None:
    now = datetime(2026, 11, 18, tzinfo=UTC)
    groups = (build_group((1, 2, 10)),)

    measurements = measure_rules((build_rule(),), groups, now)

    assert measurements[0].findings_before_count == 5
    assert measurements[0].findings_after_count == 2
    assert measurements[0].effect == AntibodyEffect.INEFFECTIVE


def test_a_rule_with_no_matching_group_is_effective_after_enough_days() -> None:
    now = datetime(2026, 11, 18, tzinfo=UTC)

    measurements = measure_rules((build_rule(),), (), now)

    assert measurements[0].findings_after_count == 0
    assert measurements[0].effect == AntibodyEffect.EFFECTIVE
