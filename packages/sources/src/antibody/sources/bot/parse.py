from antibody.contracts.finding.enums import FindingOrigin, FindingSource
from antibody.contracts.finding.schema import Finding
from antibody.sources.boilerplate.strip import strip_boilerplate
from antibody.sources.bugbot.interpret import interpret_bugbot_body
from antibody.sources.candidate.schema import Candidate
from antibody.sources.finding.build import build_finding
from antibody.sources.interpret.attach import attach_interpretation


def parse_bot_comment(candidate: Candidate, repository: str) -> Finding | None:
    """Turn an inline comment of any other review bot into a finding.

    Status and summary comments of generic bots are noise, so only review thread
    comments are parsed.

    Args:
        candidate: A candidate written by a bot with no dedicated parser.
        repository: The repository as `owner/name`.

    Returns:
        The finding, or None when the comment is not an inline complaint.
    """
    if candidate.origin is not FindingOrigin.REVIEW_THREAD:
        return None

    finding = build_finding(
        candidate, repository, FindingSource.BOT, strip_boilerplate(candidate.body)
    )

    return attach_interpretation(finding, interpret_bugbot_body(candidate.body))
