from antibody.contracts.finding.enums import FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.boilerplate.limits import MINIMUM_BODY_LENGTH_IN_CHARACTERS
from antibody.sources.boilerplate.strip import strip_boilerplate
from antibody.sources.candidate.schema import Candidate
from antibody.sources.finding.build import build_finding
from antibody.sources.humans.patterns import BOT_COMMAND_PATTERN


def parse_human_comment(candidate: Candidate, repository: str) -> Finding | None:
    """Turn a human review thread, review or comment into a finding.

    Very short bodies such as "LGTM" and commands that summon a bot such as
    "@reviewer review this PR" are not findings.

    Args:
        candidate: A candidate written by a person.
        repository: The repository as `owner/name`.

    Returns:
        The finding, or None when the text carries no complaint.
    """
    body = strip_boilerplate(candidate.body)

    if len(body) < MINIMUM_BODY_LENGTH_IN_CHARACTERS or BOT_COMMAND_PATTERN.fullmatch(body):
        return None

    return build_finding(candidate, repository, FindingSource.HUMAN, body)
