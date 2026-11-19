from pathlib import Path

from pydantic import TypeAdapter

from antibody.contracts.finding.schema import Finding
from antibody.evals.fixture.limits import (
    EXPECTED_FILE_NAME,
    FINDINGS_FILE_NAME,
    HARNESS_DIRECTORY_NAME,
)
from antibody.evals.fixture.schema import ExpectedFile, Fixture
from antibody.harness.inventory.scan import scan_harness_files

FINDINGS_ADAPTER = TypeAdapter(tuple[Finding, ...])


def load_fixture(directory: Path) -> Fixture:
    """Read one fixture folder into typed contracts.

    Args:
        directory: Folder holding findings.json, expected.json and harness/.

    Returns:
        The fixture, named after its folder.

    Raises:
        ValidationError: When a file does not match its contract.
    """
    findings = FINDINGS_ADAPTER.validate_json((directory / FINDINGS_FILE_NAME).read_bytes())
    expected = ExpectedFile.model_validate_json((directory / EXPECTED_FILE_NAME).read_bytes())

    return Fixture(
        name=directory.name,
        findings=findings,
        harness_files=scan_harness_files(directory / HARNESS_DIRECTORY_NAME),
        expected=expected,
    )
