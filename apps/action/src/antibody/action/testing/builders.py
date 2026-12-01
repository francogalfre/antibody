from datetime import UTC, datetime
from pathlib import Path

from antibody.action.artifact.schema import PatchBundle
from antibody.action.environment.load import load_step_environment
from antibody.action.steps.schema import StepContext
from antibody.ai.memory.storage.local import LocalTextFileSystem
from antibody.contracts.finding.enums import FindingOrigin, FindingSource, Severity
from antibody.contracts.finding.schema import Finding, Interpretation
from antibody.contracts.group.schema import Group
from antibody.contracts.harness.enums import RiskTier
from antibody.contracts.patch.enums import GuardrailRung, PatchAction, RunMode
from antibody.contracts.patch.schema import Patch, PatchFile
from antibody.contracts.report.schema import RunReport
from antibody.sources.fingerprint.compute import compute_group_fingerprint

REPOSITORY = "acme/widgets"
NOW = datetime(2026, 11, 19, 12, 0, tzinfo=UTC)
COMMENT_BODY = "SECRET COMMENT BODY: never use any in the api package please"


def build_finding(finding_id: str, pull_request_number: int) -> Finding:
    """Build one interpreted finding with a recognizable comment text."""
    return Finding(
        id=finding_id,
        source=FindingSource.CODERABBIT,
        origin=FindingOrigin.REVIEW_THREAD,
        repository=REPOSITORY,
        pull_request_number=pull_request_number,
        author_login="reviewer",
        body=COMMENT_BODY,
        path=None,
        line=None,
        url=f"https://github.com/{REPOSITORY}/pull/{pull_request_number}#r{finding_id}",
        created_at=NOW,
        interpretation=Interpretation(
            problem="The api package uses any", severity=Severity.MEDIUM, suggested_layer=None
        ),
    )


def build_group(pull_request_numbers: tuple[int, ...]) -> Group:
    """Build a group with one finding per pull request number."""
    findings = tuple(build_finding(f"f{number}", number) for number in pull_request_numbers)
    fingerprint = compute_group_fingerprint(tuple(finding.id for finding in findings))

    return Group(
        id=f"group-{fingerprint[:8]}",
        fingerprint=fingerprint,
        label="Avoid any in the api package",
        findings=findings,
        pull_request_count=len(pull_request_numbers),
    )


def build_patch(
    paths: tuple[str, ...], group: Group, risk_tier: RiskTier = RiskTier.STANDARD
) -> Patch:
    """Build an improvement patch that writes the given paths."""
    return Patch(
        mode=RunMode.IMPROVEMENT,
        group_fingerprint=group.fingerprint,
        rung=GuardrailRung.SCOPED_INSTRUCTION,
        risk_tier=risk_tier,
        title="stop any in the api",
        summary="Adds a scoped rule.",
        reasoning="A scoped rule is the smallest change.",
        files=tuple(
            PatchFile(
                path=path,
                action=PatchAction.CREATE,
                content="Never use any.\n",
                reason="New scoped rule.",
            )
            for path in paths
        ),
        evidence_urls=tuple(finding.url for finding in group.findings),
    )


def build_bundle(patches: tuple[Patch, ...], groups: tuple[Group, ...]) -> PatchBundle:
    """Build the artifact the agent job would write."""
    return PatchBundle(
        cursor=NOW.isoformat(),
        report=RunReport(
            repository=REPOSITORY,
            mode=RunMode.IMPROVEMENT,
            started_at=NOW,
            finished_at=NOW,
            findings_count=sum(len(group.findings) for group in groups),
            groups=groups,
            patches=patches,
            skipped_group_fingerprints=(),
            cost_in_dollars=0.04,
        ),
        remembered_findings=(),
    )


def build_context(checkout_directory: Path) -> StepContext:
    """Build a step context rooted in a checkout folder."""
    return StepContext(
        environment=load_step_environment(
            {"GITHUB_REPOSITORY": REPOSITORY, "GITHUB_WORKSPACE": str(checkout_directory)}
        ),
        process_environment={},
        checkout_directory=checkout_directory,
        now=NOW,
        file_system=LocalTextFileSystem(),
    )
