import tempfile
from pathlib import Path

from antibody.action.diagnosis.materialize import materialize_repository
from antibody.contracts.audit.schema import HarnessAudit
from antibody.github.client.schema import GitHubClient
from antibody.harness.audit.build import build_harness_audit
from antibody.harness.audit.schema import AuditInput
from antibody.harness.detect.tools import detect_tools
from antibody.harness.inventory.scan import scan_harness_files


def audit_directory(repository: str, directory: Path) -> HarnessAudit:
    """Audit a rebuilt tree."""
    return build_harness_audit(
        AuditInput(
            repository=repository,
            checkout_directory=directory,
            harness_files=scan_harness_files(directory),
            detected_tools=detect_tools(directory),
        )
    )


async def audit_repository_without_checkout(client: GitHubClient, repository: str) -> HarnessAudit:
    """Audit the default branch by reading its tree through the GitHub API."""
    with tempfile.TemporaryDirectory() as temporary_directory:
        directory = Path(temporary_directory)
        await materialize_repository(client, repository, directory)

        return audit_directory(repository, directory)
