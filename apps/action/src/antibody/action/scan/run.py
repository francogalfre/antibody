from datetime import datetime, timedelta

from antibody.action.collection.findings import collect_findings
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.group.schema import Group
from antibody.github.client.schema import GitHubClient
from antibody.sources.grouping.group import group_findings
from antibody.sources.grouping.rank import rank_groups_by_recurrence
from antibody.sources.grouping.schema import Embedder


async def scan_repository(
    client: GitHubClient,
    repository: str,
    now: datetime,
    embedder: Embedder,
) -> tuple[Group, ...]:
    """Collect and group the recent feedback of a repository, ranked by recurrence. No model."""
    configuration = AntibodyConfiguration()
    since = now - timedelta(days=configuration.lookback_in_days)

    findings = await collect_findings(client, repository, since, configuration)
    groups = group_findings(findings, embedder, configuration.minimum_pull_requests_per_group)

    return rank_groups_by_recurrence(groups)
