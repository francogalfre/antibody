from antibody.action.writer.evidence import render_pull_request_link
from antibody.action.writer.limits import (
    DESCRIPTION_COMMENTS_MAX_COUNT,
    NOTHING_UNADDRESSED_TEXT,
    SOURCE_NAMES,
    UNADDRESSED_NO_PATH_TEXT,
    UNADDRESSED_NOT_RECURRING_TEXT,
    UNADDRESSED_OUTSIDE_HARNESS_TEXT,
)
from antibody.action.writer.neutralize import render_code_span
from antibody.action.writer.plural import count_noun
from antibody.action.writer.priority import rank_findings
from antibody.action.writer.schema import BodyInput
from antibody.contracts.finding.schema import Finding
from antibody.harness.allowlist.check import check_path

UNADDRESSED_TABLE_HEADER = "| Comment | File | Why it is not addressed |\n| --- | --- | --- |"


def select_unaddressed_findings(body_input: BodyInput) -> tuple[Finding, ...]:
    """Pick the comments read in this run that the change does not cover."""
    if body_input.reading is None:
        return ()

    covered: frozenset[str] = (
        frozenset(finding.id for finding in body_input.group.findings)
        if body_input.group
        else frozenset()
    )

    return rank_findings(
        tuple(finding for finding in body_input.reading.findings if finding.id not in covered)
    )


def render_unaddressed_reason(finding: Finding) -> str:
    """Explain why one comment is left out, from its file and the harness write rules."""
    if finding.path is None:
        return UNADDRESSED_NO_PATH_TEXT

    if not check_path(finding.path).is_writable:
        return UNADDRESSED_OUTSIDE_HARNESS_TEXT

    return UNADDRESSED_NOT_RECURRING_TEXT


def render_unaddressed_row(finding: Finding, repository: str) -> str:
    """Render one row: who said it, where, and why this change leaves it."""
    comment = f"{SOURCE_NAMES[finding.source]} {render_pull_request_link(finding, repository)}"
    file = render_code_span(finding.path) if finding.path else "none"

    return f"| {comment} | {file} | {render_unaddressed_reason(finding)} |"


def render_unaddressed(body_input: BodyInput) -> str:
    """Give one row per comment this change does not cover, or say that none is left."""
    findings = select_unaddressed_findings(body_input)

    if not findings:
        return NOTHING_UNADDRESSED_TEXT

    shown = findings[:DESCRIPTION_COMMENTS_MAX_COUNT]
    rows = [render_unaddressed_row(finding, body_input.repository) for finding in shown]
    table = "\n".join([UNADDRESSED_TABLE_HEADER, *rows])
    hidden_count = len(findings) - len(shown)

    if hidden_count == 0:
        return table

    return f"{table}\n\nAnd {count_noun(hidden_count, 'more comment')} not listed here."
