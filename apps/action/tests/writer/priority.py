from antibody.action.testing.builders import build_finding
from antibody.action.writer.priority import rank_findings
from antibody.contracts.finding.enums import Severity
from antibody.contracts.finding.schema import Finding, Interpretation


def with_severity(finding_id: str, severity: Severity) -> Finding:
    finding = build_finding(finding_id, 1)

    return finding.model_copy(
        update={
            "interpretation": Interpretation(
                problem=finding.interpretation.problem if finding.interpretation else "x",
                severity=severity,
                suggested_layer=None,
            )
        }
    )


def test_high_severity_comments_come_first() -> None:
    low = with_severity("low", Severity.LOW)
    high = with_severity("high", Severity.HIGH)
    medium = with_severity("medium", Severity.MEDIUM)

    ranked = rank_findings((low, high, medium))

    assert [finding.id for finding in ranked] == ["high", "medium", "low"]
