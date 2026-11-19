from dataclasses import dataclass
from datetime import datetime

from antibody.action.steps.agent.redact import redact_group
from antibody.action.steps.agent.schema import Analysis
from antibody.contracts.audit.schema import HarnessAudit
from antibody.contracts.patch.enums import RunMode
from antibody.contracts.patch.schema import Patch
from antibody.contracts.report.schema import AntibodyMeasurement, GroupOutcome, RunReport


@dataclass(frozen=True)
class ReportInput:
    repository: str
    mode: RunMode
    started_at: datetime
    finished_at: datetime
    findings_count: int
    audit: HarnessAudit | None
    analysis: Analysis
    patches: tuple[Patch, ...]
    outcomes: tuple[GroupOutcome, ...]
    measurements: tuple[AntibodyMeasurement, ...]
    cost_in_dollars: float


def build_run_report(report_input: ReportInput) -> RunReport:
    """Build the run report with the comment text of every finding removed."""
    analysis = report_input.analysis
    skipped = report_input.analysis.skipped

    return RunReport(
        repository=report_input.repository,
        mode=report_input.mode,
        started_at=report_input.started_at,
        finished_at=report_input.finished_at,
        findings_count=report_input.findings_count,
        audit=report_input.audit,
        groups=tuple(redact_group(group) for group in analysis.groups),
        patches=report_input.patches,
        outcomes=(*report_input.outcomes, *skipped),
        measurements=report_input.measurements,
        skipped_group_fingerprints=tuple(item.group_fingerprint or "" for item in skipped),
        cost_in_dollars=report_input.cost_in_dollars,
    )
