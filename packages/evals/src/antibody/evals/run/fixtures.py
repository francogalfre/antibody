from pathlib import Path

from antibody.evals.fixture.load import load_fixture
from antibody.evals.run.agent import run_agent
from antibody.evals.run.grouping import run_grouping
from antibody.evals.run.schema import AgentResult, AgentRunRequest, GroupingReport
from antibody.sources.grouping.schema import Embedder


def run_grouping_on_fixtures(directories: tuple[Path, ...], embedder: Embedder) -> GroupingReport:
    """Measure the grouping on every fixture folder. No model is called."""
    return GroupingReport(
        results=tuple(run_grouping(load_fixture(directory), embedder) for directory in directories)
    )


async def run_agent_on_fixtures(
    directories: tuple[Path, ...], request: AgentRunRequest
) -> tuple[AgentResult, ...]:
    """Run the engineer and the reviewer on every fixture folder, one after the other."""
    return tuple([await run_agent(load_fixture(directory), request) for directory in directories])
