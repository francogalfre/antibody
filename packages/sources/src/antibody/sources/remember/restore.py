from antibody.contracts.finding.schema import Finding, Interpretation
from antibody.contracts.state.schema import RememberedFinding
from antibody.sources.remember.defaults import REMEMBERED_AUTHOR_LOGIN, REMEMBERED_ORIGIN


def restore_finding(remembered: RememberedFinding, repository: str) -> Finding:
    """Turn a remembered finding back into a finding that can be grouped.

    Args:
        remembered: A finding read from state.
        repository: The repository as `owner/name`.

    Returns:
        A finding whose body and interpreted problem are the remembered problem.
    """
    return Finding(
        id=remembered.id,
        source=remembered.source,
        origin=REMEMBERED_ORIGIN,
        repository=repository,
        pull_request_number=remembered.pull_request_number,
        author_login=REMEMBERED_AUTHOR_LOGIN,
        body=remembered.problem,
        path=None,
        line=None,
        url=remembered.url,
        created_at=remembered.created_at,
        interpretation=Interpretation(
            problem=remembered.problem, severity=remembered.severity, suggested_layer=None
        ),
    )
