import asyncio
from datetime import datetime

import structlog

from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.finding.schema import Finding
from antibody.github.client.schema import GitHubClient
from antibody.sources.candidate.annotation import build_failed_check_candidates
from antibody.sources.candidate.comment import build_comment_candidates
from antibody.sources.candidate.review import build_review_candidates
from antibody.sources.candidate.schema import Candidate
from antibody.sources.candidate.thread import build_thread_candidates
from antibody.sources.dispatch.parse import parse_candidates

logger = structlog.get_logger()


async def collect_candidates(
    client: GitHubClient, repository: str, since: datetime
) -> tuple[Candidate, ...]:
    """Collect every kind of raw feedback since a moment and turn it into candidates."""
    threads, reviews, comments, annotations = await asyncio.gather(
        client.collect_review_threads(repository, since),
        client.collect_reviews(repository, since),
        client.collect_issue_comments(repository, since),
        client.collect_failed_annotations(repository, since),
    )

    return (
        *build_thread_candidates(threads),
        *build_review_candidates(reviews),
        *build_comment_candidates(comments),
        *build_failed_check_candidates(annotations),
    )


async def collect_findings(
    client: GitHubClient,
    repository: str,
    since: datetime,
    configuration: AntibodyConfiguration,
) -> tuple[Finding, ...]:
    """Collect findings since a moment, dropping ignored and unrelated authors."""
    candidates = await collect_candidates(client, repository, since)
    findings = parse_candidates(candidates, repository, configuration)

    logger.info("action.collect.done", candidates=len(candidates), findings=len(findings))

    return findings
