from antibody.contracts.finding.enums import Severity
from antibody.contracts.harness.enums import HarnessLayer

GREPTILE_SEVERITIES: dict[str, Severity] = {
    "logic": Severity.HIGH,
    "correctness": Severity.HIGH,
    "security": Severity.HIGH,
    "syntax": Severity.HIGH,
    "performance": Severity.MEDIUM,
    "style": Severity.LOW,
}
GREPTILE_LAYERS: dict[str, HarnessLayer] = {
    "style": HarnessLayer.LINT_AND_FORMAT,
}
