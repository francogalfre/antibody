import re

from antibody.evals.fixture.limits import FIXTURES_DIRECTORY
from antibody.evals.fixture.load import load_fixture
from antibody.evals.fixture.names import list_fixture_directories

EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.IGNORECASE)
MAXIMUM_FIXTURE_BYTES = 300_000
MINIMUM_FIXTURE_COUNT = 3


def test_there_are_at_least_three_fixtures() -> None:
    assert len(list_fixture_directories(FIXTURES_DIRECTORY)) >= MINIMUM_FIXTURE_COUNT


def test_every_fixture_parses_into_contracts() -> None:
    for directory in list_fixture_directories(FIXTURES_DIRECTORY):
        fixture = load_fixture(directory)

        assert fixture.findings
        assert fixture.harness_files
        assert fixture.expected.problems


def test_expected_problems_only_name_recorded_findings() -> None:
    for directory in list_fixture_directories(FIXTURES_DIRECTORY):
        fixture = load_fixture(directory)
        recorded_ids = {finding.id for finding in fixture.findings}

        for problem in fixture.expected.problems:
            assert set(problem.finding_ids) <= recorded_ids


def test_fixtures_are_anonymized() -> None:
    for directory in list_fixture_directories(FIXTURES_DIRECTORY):
        fixture = load_fixture(directory)

        for finding in fixture.findings:
            assert finding.repository.startswith("acme/")
            assert finding.author_login.startswith("reviewer-")
            assert finding.url.startswith(f"https://github.com/{finding.repository}/pull/")
            assert EMAIL_PATTERN.search(finding.body) is None


def test_fixtures_stay_small() -> None:
    for directory in list_fixture_directories(FIXTURES_DIRECTORY):
        total = sum(path.stat().st_size for path in directory.rglob("*") if path.is_file())

        assert total < MAXIMUM_FIXTURE_BYTES
