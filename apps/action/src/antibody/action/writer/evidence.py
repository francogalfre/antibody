from collections import Counter

from antibody.action.writer.limits import GITHUB_URL_PREFIX, SOURCE_NAMES
from antibody.action.writer.neutralize import render_code_span
from antibody.action.writer.schema import BodyInput
from antibody.contracts.group.schema import Group


def count_sources(group: Group) -> str:
    """Count the findings of a group by who raised them, like `CodeRabbit (3), humans (2)`."""
    counts = Counter(finding.source for finding in group.findings)

    return ", ".join(f"{SOURCE_NAMES[source]} ({count})" for source, count in counts.most_common())


def render_evidence_links(body_input: BodyInput) -> str:
    """Link the findings that justify the change, built from ids and urls, never from text."""
    group = body_input.group
    prefix = f"{GITHUB_URL_PREFIX}{body_input.repository}/".casefold()

    if group is None:
        return ", ".join(
            render_code_span(check_id) for check_id in body_input.patch.audit_check_ids
        )

    cited = set(body_input.patch.evidence_urls)
    links = (
        f"[#{finding.pull_request_number}]({finding.url})"
        for finding in group.findings
        if finding.url in cited and finding.url.casefold().startswith(prefix)
    )

    return " ".join(links)
