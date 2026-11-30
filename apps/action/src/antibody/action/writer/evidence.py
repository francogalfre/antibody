from collections import Counter

from antibody.action.writer.limits import GITHUB_URL_PREFIX, SOURCE_NAMES
from antibody.action.writer.neutralize import neutralize_text, render_code_span
from antibody.action.writer.schema import BodyInput
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group


def count_sources(group: Group) -> str:
    """Count the findings of a group by who raised them, like `CodeRabbit (3), humans (2)`."""
    counts = Counter(finding.source for finding in group.findings)

    return ", ".join(f"{SOURCE_NAMES[source]} ({count})" for source, count in counts.most_common())


def render_finding_line(finding: Finding) -> str:
    """Link one finding with who raised it and where, built from ids and urls, never from text."""
    author = render_code_span(finding.author_login)
    place = f" on {render_code_span(finding.path)}" if finding.path else ""

    return (
        f"- [#{finding.pull_request_number}]({finding.url}): "
        f"{SOURCE_NAMES[finding.source]}, {author}{place}"
    )


def render_finding_lines(body_input: BodyInput) -> list[str]:
    """Link the findings that justify the change, inside this repository only."""
    group = body_input.group

    if group is None:
        return []

    prefix = f"{GITHUB_URL_PREFIX}{body_input.repository}/".casefold()
    cited = set(body_input.patch.evidence_urls)

    return [
        render_finding_line(finding)
        for finding in group.findings
        if finding.url in cited and finding.url.casefold().startswith(prefix)
    ]


def render_audit_lines(body_input: BodyInput) -> list[str]:
    """List the failing audit checks the patch cites, with the detail the audit recorded."""
    audit = body_input.audit
    checks = audit.checks if audit else ()
    cited = set(body_input.patch.audit_check_ids)
    repository = body_input.repository

    lines = [
        f"- {render_code_span(check.id)}: {neutralize_text(check.title, repository)}. "
        f"{neutralize_text(check.detail, repository)}"
        for check in checks
        if check.id in cited
    ]
    unknown_ids = sorted(cited - {check.id for check in checks})

    return [*lines, *(f"- {render_code_span(check_id)}" for check_id in unknown_ids)]


def render_evidence(body_input: BodyInput) -> str:
    """Render what the reviewers said, or what the audit found, one line each."""
    lines = render_finding_lines(body_input) or render_audit_lines(body_input)

    return "\n".join(lines) or "No linked evidence."
