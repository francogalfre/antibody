from datetime import datetime, timedelta

from antibody.action.collection.findings import collect_findings
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.group.schema import Group
from antibody.github.client.schema import GitHubClient
from antibody.github.collect.limits import MAXIMUM_PULL_REQUESTS_PER_COLLECTION
from antibody.sources.grouping.group import group_findings
from antibody.sources.grouping.rank import rank_groups_by_recurrence
from antibody.sources.grouping.schema import Embedder
from antibody.sources.grouping.ubiquity import split_environment_noise


async def scan_repository(
    client: GitHubClient,
    repository: str,
    now: datetime,
    embedder: Embedder,
) -> tuple[Group, ...]:
    """Collect and group the recent feedback of a repository, ranked by recurrence. No model.

    Refuses to start when the GraphQL points budget cannot cover a capped scan, and leaves
    out CI groups that span most pull requests, which are environment noise.
    """
    await client.ensure_points_budget(MAXIMUM_PULL_REQUESTS_PER_COLLECTION)

    configuration = AntibodyConfiguration()
    since = now - timedelta(days=configuration.lookback_in_days)

    collection = await collect_findings(client, repository, since, configuration)
    findings = collection.findings
    groups = group_findings(findings, embedder, configuration.minimum_pull_requests_per_group)

    total_pull_request_count = await client.count_pull_requests(repository, since)
    split = split_environment_noise(groups, total_pull_request_count)

    return rank_groups_by_recurrence(split.kept)
