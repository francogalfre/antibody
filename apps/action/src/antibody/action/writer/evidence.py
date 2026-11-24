from collections import Counter

from antibody.action.writer.limits import (
    EVIDENCE_LISTED_MAX_COUNT,
    GITHUB_URL_PREFIX,
    NO_EVIDENCE_TEXT,
    NOT_SUMMARIZED_TEXT,
    SOURCE_NAMES,
)
from antibody.action.writer.neutralize import neutralize_text, render_code_span
from antibody.action.writer.plural import count_noun
from antibody.action.writer.schema import BodyInput
from antibody.contracts.finding.schema import Finding
from antibody.contracts.group.schema import Group


def count_sources(group: Group) -> str:
    """Count the findings of a group by who raised them, like `CodeRabbit (3), humans (2)`."""
    counts = Counter(finding.source for finding in group.findings)

    return ", ".join(f"{SOURCE_NAMES[source]} ({count})" for source, count in counts.most_common())


def render_pull_request_link(finding: Finding, repository: str) -> str:
    """Link the comment when it lives inside this repository, name the pull request otherwise."""
    prefix = f"{GITHUB_URL_PREFIX}{repository}/".casefold()

    if finding.url.casefold().startswith(prefix):
        return f"[#{finding.pull_request_number}]({finding.url})"

    return f"pull request {finding.pull_request_number}"


def render_finding_line(finding: Finding, repository: str) -> str:
    """Describe one finding: link, who said it, where, and the interpreted problem."""
    author = render_code_span(finding.author_login)
    place = f" on {render_code_span(finding.path)}" if finding.path else ""
    interpretation = finding.interpretation
    problem = (
        neutralize_text(interpretation.problem, repository)
        if interpretation
        else NOT_SUMMARIZED_TEXT
    )

    return (
        f"- {render_pull_request_link(finding, repository)}: "
        f"{SOURCE_NAMES[finding.source]}, {author}{place}: {problem}"
    )


def render_finding_lines(
    findings: tuple[Finding, ...], repository: str, maximum_count: int
) -> list[str]:
    """List findings up to a cap, then say how many more there are."""
    lines = [render_finding_line(finding, repository) for finding in findings[:maximum_count]]
    hidden_count = len(findings) - maximum_count

    if hidden_count > 0:
        lines.append(f"- and {hidden_count} more")

    return lines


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


def render_group_lines(body_input: BodyInput) -> list[str]:
    """List the comments of the recurring group the change addresses, each with who said it."""
    group = body_input.group

    if group is None:
        return []

    heading = (
        f"{count_noun(len(group.findings), 'comment')} in {group.pull_request_count} pull requests:"
    )

    return [
        heading,
        "",
        *render_finding_lines(group.findings, body_input.repository, EVIDENCE_LISTED_MAX_COUNT),
    ]


def render_evidence(body_input: BodyInput) -> str:
    """Render what the reviewers said, or what the audit found, one line each."""
    lines = render_group_lines(body_input) or render_audit_lines(body_input)

    return "\n".join(lines) or NO_EVIDENCE_TEXT
