from pathlib import Path

MINIMUM_FINDINGS_PER_EXPECTED_PROBLEM = 2
FINDINGS_FILE_NAME = "findings.json"
EXPECTED_FILE_NAME = "expected.json"
HARNESS_DIRECTORY_NAME = "harness"
FIXTURES_DIRECTORY = Path(__file__).resolve().parents[4] / "fixtures"
