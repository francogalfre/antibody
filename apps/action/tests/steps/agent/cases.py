from antibody.action.steps.agent.cases import keep_first_failing_checks
from antibody.action.steps.agent.limits import FAILING_CHECKS_PER_CASE_MAX_COUNT
from antibody.contracts.audit.schema import AuditCheck, HarnessAudit
from antibody.contracts.harness.enums import HarnessLayer


def build_check(check_id: str, *, is_passing: bool) -> AuditCheck:
    return AuditCheck(
        id=check_id,
        layer=HarnessLayer.INSTRUCTIONS,
        title="title",
        is_passing=is_passing,
        detail="detail",
    )


def test_only_the_first_failing_checks_stay_and_passing_checks_are_kept() -> None:
    checks = (
        build_check("passing", is_passing=True),
        *(build_check(f"failing-{number}", is_passing=False) for number in range(5)),
    )
    audit = HarnessAudit(
        repository="acme/widgets", detected_tools=(), harness_paths=(), checks=checks, score=10
    )

    kept = keep_first_failing_checks(audit)

    failing_ids = [check.id for check in kept.checks if not check.is_passing]
    assert len(failing_ids) == FAILING_CHECKS_PER_CASE_MAX_COUNT
    assert failing_ids == ["failing-0", "failing-1"]
    assert any(check.id == "passing" for check in kept.checks)
