from datetime import datetime

from antibody.action.diagnosis.audit import audit_repository_without_checkout
from antibody.action.diagnosis.problems import describe_top_problems
from antibody.action.scan.run import scan_repository
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.diagnosis.schema import Diagnosis
from antibody.github.client.schema import GitHubClient
from antibody.sources.grouping.schema import Embedder


async def diagnose_repository(
    client: GitHubClient, repository: str, now: datetime, embedder: Embedder
) -> Diagnosis:
    """Audit the harness and rank the recurring problems of a repository. No model, no checkout."""
    audit = await audit_repository_without_checkout(client, repository)
    ranked_groups = await scan_repository(client, repository, now, embedder)

    return Diagnosis(
        audit=audit,
        top_problems=describe_top_problems(ranked_groups),
        lookback_in_days=AntibodyConfiguration().lookback_in_days,
        generated_at=now,
    )
