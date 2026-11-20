from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group
from antibody.contracts.report.schema import RunReport


def redact_finding(finding: Finding) -> Finding:
    """Drop the comment text of a finding. The reader's words stay."""
    return finding.model_copy(update={"body": ""})


def redact_group(group: Group) -> Group:
    """Drop the comment text of every finding of a group, so later jobs never see it."""
    return group.model_copy(
        update={"findings": tuple(redact_finding(finding) for finding in group.findings)}
    )


def redact_report(report: RunReport) -> RunReport:
    """Drop the comment text of every finding of a report, again, before it leaves the job."""
    return report.model_copy(
        update={"groups": tuple(redact_group(group) for group in report.groups)}
    )
