from antibody.action.testing.embedder import ConstantEmbedder
from antibody.evals.fixture.schema import Fixture
from antibody.evals.report.render import render_grouping_table
from antibody.evals.run.grouping import run_grouping
from antibody.evals.run.schema import GroupingReport
from antibody.sources.grouping.schema import Embedder


def test_perfect_grouping_scores_one(tiny_fixture: Fixture, keyword_embedder: Embedder) -> None:
    result = run_grouping(tiny_fixture, keyword_embedder)

    assert result.group_count == 2
    assert result.score.precision == 1.0
    assert result.score.recall == 1.0


def test_one_big_group_keeps_recall_and_loses_precision(tiny_fixture: Fixture) -> None:
    result = run_grouping(tiny_fixture, ConstantEmbedder())

    assert result.group_count == 1
    assert result.score.recall == 1.0
    assert result.score.precision == 6 / 15


def test_table_has_one_row_per_fixture(tiny_fixture: Fixture, keyword_embedder: Embedder) -> None:
    result = run_grouping(tiny_fixture, keyword_embedder)

    table = render_grouping_table(GroupingReport(results=(result,)))

    assert table.splitlines()[1].startswith("widgets")
