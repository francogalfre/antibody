from datetime import UTC, datetime

from antibody.ai.memory.state.limits import MAXIMUM_REMEMBERED_FINDINGS, MAXIMUM_TRACKED_RULES
from antibody.ai.memory.state.remember import remember_findings_in_state
from antibody.ai.memory.state.track import apply_measurements, track_rule
from antibody.ai.memory.state.vaccinate import mark_vaccinated
from antibody.contracts.finding.enums import FindingSource, Severity
from antibody.contracts.patch.enums import GuardrailRung
from antibody.contracts.report.schema import AntibodyMeasurement
from antibody.contracts.state.enums import AntibodyEffect
from antibody.contracts.state.schema import RememberedFinding, StateFile, TrackedRule


def build_remembered(number: int) -> RememberedFinding:
    return RememberedFinding(
        id=f"finding-{number}",
        source=FindingSource.HUMAN,
        pull_request_number=1,
        url="https://github.com/acme/widgets/pull/1#r1",
        problem="Missing guard.",
        severity=Severity.LOW,
        created_at=datetime.fromtimestamp(1_700_000_000 + number, tz=UTC),
    )


def build_rule(path: str) -> TrackedRule:
    return TrackedRule(
        path=path,
        group_fingerprint="fingerprint-one",
        created_at=datetime(2026, 10, 1, tzinfo=UTC),
        findings_before_count=4,
        findings_after_count=None,
        rung=GuardrailRung.LINT_RULE,
        pull_request_url="https://github.com/acme/widgets/pull/9",
    )


def test_marking_vaccinated_sets_the_flag() -> None:
    assert mark_vaccinated(StateFile()).is_vaccinated is True


def test_remembered_findings_are_bounded_to_the_newest() -> None:
    findings = tuple(build_remembered(number) for number in range(MAXIMUM_REMEMBERED_FINDINGS + 5))

    state = remember_findings_in_state(StateFile(), findings)

    assert len(state.remembered_findings) == MAXIMUM_REMEMBERED_FINDINGS
    assert state.remembered_findings[0].id == "finding-5"


def test_remembered_findings_replace_known_ids() -> None:
    first = remember_findings_in_state(StateFile(), (build_remembered(1),))
    changed = build_remembered(1).model_copy(update={"problem": "Changed."})

    state = remember_findings_in_state(first, (changed,))

    assert [finding.problem for finding in state.remembered_findings] == ["Changed."]


def test_tracked_rules_are_bounded_and_replaced_by_path() -> None:
    state = StateFile()

    for number in range(MAXIMUM_TRACKED_RULES + 3):
        state = track_rule(state, build_rule(f"rule-{number}.md"))

    state = track_rule(state, build_rule("rule-202.md"))

    assert len(state.tracked_rules) == MAXIMUM_TRACKED_RULES
    assert state.tracked_rules[-1].path == "rule-202.md"


def test_measurements_update_the_effect_of_matching_rules_only() -> None:
    state = track_rule(track_rule(StateFile(), build_rule("a.md")), build_rule("b.md"))
    measurement = AntibodyMeasurement(
        path="a.md",
        group_fingerprint="fingerprint-one",
        effect=AntibodyEffect.EFFECTIVE,
        findings_before_count=4,
        findings_after_count=0,
    )

    updated = apply_measurements(state, (measurement,))

    assert updated.tracked_rules[0].effect == AntibodyEffect.EFFECTIVE
    assert updated.tracked_rules[0].findings_after_count == 0
    assert updated.tracked_rules[0].rung == GuardrailRung.LINT_RULE
    assert updated.tracked_rules[1].effect == AntibodyEffect.PENDING
