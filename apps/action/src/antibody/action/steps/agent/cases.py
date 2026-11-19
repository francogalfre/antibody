from dataclasses import dataclass
from pathlib import Path

from antibody.action.steps.agent.limits import SENSITIVE_LAYERS
from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.configuration.enums import SupportedAgent
from antibody.contracts.group.schema import Group
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.patch.enums import RunMode
from antibody.harness.audit.build import build_harness_audit
from antibody.harness.audit.schema import AuditInput
from antibody.harness.detect.tools import detect_tools


@dataclass(frozen=True)
class CaseBase:
    repository: str
    supported_agents: tuple[SupportedAgent, ...]
    harness_files: tuple[HarnessFile, ...]
    memory: MemoryFile
    checkout_directory: Path


def build_improvement_case(base: CaseBase, group: Group) -> CaseFile:
    """Build the case file of one recurring group."""
    return CaseFile(
        repository=base.repository,
        mode=RunMode.IMPROVEMENT,
        supported_agents=base.supported_agents,
        group=group,
        audit=None,
        harness_files=base.harness_files,
        memory=base.memory,
    )


def build_vaccine_case(base: CaseBase, audit: HarnessAudit) -> CaseFile:
    """Build one initial vaccine case file around an audit."""
    return CaseFile(
        repository=base.repository,
        mode=RunMode.INITIAL_VACCINE,
        supported_agents=base.supported_agents,
        group=None,
        audit=audit,
        harness_files=base.harness_files,
        memory=base.memory,
    )


def audit_checkout(base: CaseBase) -> HarnessAudit:
    """Audit the checkout against the harness layers."""
    return build_harness_audit(
        AuditInput(
            repository=base.repository,
            checkout_directory=base.checkout_directory,
            harness_files=base.harness_files,
            detected_tools=detect_tools(base.checkout_directory),
        )
    )


def keep_layers(audit: HarnessAudit, *, is_sensitive: bool) -> HarnessAudit:
    """Keep only the checks of the sensitive layers, or only the others."""
    checks = tuple(
        check for check in audit.checks if (check.layer in SENSITIVE_LAYERS) is is_sensitive
    )

    return audit.model_copy(update={"checks": checks})


def build_vaccine_cases(base: CaseBase, audit: HarnessAudit) -> tuple[CaseFile, ...]:
    """Build one standard case, plus a sensitive one when a sensitive layer has a failing check."""
    sensitive_audit = keep_layers(audit, is_sensitive=True)
    cases = [build_vaccine_case(base, keep_layers(audit, is_sensitive=False))]

    if any(not check.is_passing for check in sensitive_audit.checks):
        cases.append(build_vaccine_case(base, sensitive_audit))

    return tuple(cases)
