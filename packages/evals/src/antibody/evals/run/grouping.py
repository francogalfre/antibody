from antibody.evals.fixture.schema import Fixture
from antibody.evals.measure.pairs import list_pairs
from antibody.evals.measure.score import score_pairs
from antibody.evals.run.limits import MINIMUM_PULL_REQUESTS_PER_GROUP
from antibody.evals.run.schema import GroupingResult
from antibody.sources.grouping.group import group_findings
from antibody.sources.grouping.schema import Embedder


def run_grouping(fixture: Fixture, embedder: Embedder) -> GroupingResult:
    """Group the findings of one fixture and score the pairs against what a human expects.

    Args:
        fixture: The recorded findings and the expected problems.
        embedder: Turns finding bodies into vectors.

    Returns:
        The group count and the pair precision and recall.
    """
    groups = group_findings(fixture.findings, embedder, MINIMUM_PULL_REQUESTS_PER_GROUP)

    predicted = list_pairs([[finding.id for finding in group.findings] for group in groups])
    expected = list_pairs([problem.finding_ids for problem in fixture.expected.problems])

    return GroupingResult(
        fixture_name=fixture.name,
        finding_count=len(fixture.findings),
        group_count=len(groups),
        expected_problem_count=len(fixture.expected.problems),
        score=score_pairs(predicted, expected),
    )
