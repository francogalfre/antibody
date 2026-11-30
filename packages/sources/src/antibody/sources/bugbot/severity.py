from antibody.contracts.finding.enums import Severity

BUGBOT_SEVERITIES: dict[str, Severity] = {
    "high": Severity.HIGH,
    "medium": Severity.MEDIUM,
    "low": Severity.LOW,
}
