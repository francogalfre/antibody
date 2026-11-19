from antibody.contracts.diagnosis.limits import TOP_PROBLEMS_MAX_COUNT
from antibody.contracts.diagnosis.schema import DiagnosedProblem
from antibody.contracts.group.schema import Group


def describe_problem(group: Group) -> DiagnosedProblem:
    """Describe one group for the diagnosis, with links only."""
    return DiagnosedProblem(
        label=group.label,
        group_fingerprint=group.fingerprint,
        finding_count=len(group.findings),
        pull_request_count=group.pull_request_count,
        evidence_urls=tuple(finding.url for finding in group.findings),
    )


def describe_top_problems(ranked_groups: tuple[Group, ...]) -> tuple[DiagnosedProblem, ...]:
    """Describe the most recurring groups."""
    return tuple(describe_problem(group) for group in ranked_groups[:TOP_PROBLEMS_MAX_COUNT])
