from antibody.contracts.finding.enums import Severity

CODERABBIT_SEVERITIES: dict[str, Severity] = {
    "critical": Severity.HIGH,
    "major": Severity.HIGH,
    "minor": Severity.MEDIUM,
    "trivial": Severity.LOW,
    "nitpick": Severity.LOW,
}
