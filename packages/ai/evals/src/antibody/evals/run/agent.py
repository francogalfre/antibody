import tempfile
from pathlib import Path

from antibody.action.steps.agent.cases import build_improvement_case
from antibody.action.steps.agent.decide import decide_case_files
from antibody.action.steps.agent.schema import CaseBase, CaseTools
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.clock.create import create_run_deadline
from antibody.ai.shared.clock.monotonic import MonotonicClock
from antibody.contracts.case.schema import CaseFile
from antibody.contracts.configuration.enums import SupportedAgent
from antibody.contracts.memory.schema import MemoryFile
from antibody.evals.fixture.schema import Fixture
from antibody.evals.run.limits import MAXIMUM_RUN_MINUTES, MINIMUM_PULL_REQUESTS_PER_GROUP
from antibody.evals.run.materialize import write_harness_files
from antibody.evals.run.schema import AgentResult, AgentRunRequest
from antibody.evals.run.silent import SilentCommandRunner
from antibody.evals.run.summary import summarize_outcomes
from antibody.sources.grouping.group import group_findings
from antibody.sources.grouping.rank import rank_groups_by_recurrence


def build_case_files(
    fixture: Fixture, request: AgentRunRequest, checkout_directory: Path
) -> tuple[CaseFile, ...]:
    """Build one improvement case file for each of the top recurring groups."""
    groups = group_findings(fixture.findings, request.embedder, MINIMUM_PULL_REQUESTS_PER_GROUP)
    top_groups = rank_groups_by_recurrence(groups)[: request.groups_per_fixture]

    base = CaseBase(
        repository=fixture.findings[0].repository,
        supported_agents=(SupportedAgent.CLAUDE_CODE,),
        harness_files=fixture.harness_files,
        memory=MemoryFile(sections=()),
        checkout_directory=checkout_directory,
    )

    return tuple(build_improvement_case(base, group) for group in top_groups)


async def run_agent(fixture: Fixture, request: AgentRunRequest) -> AgentResult:
    """Run the engineer and the reviewer on the top groups of one fixture.

    The groups share one budget, and no command ever runs.

    Args:
        fixture: The recorded findings and harness.
        request: The embedder, the role models, the budget and how many groups to try.

    Returns:
        What happened to each group, the cost and the approved patches.
    """
    budget = SequentialBudget(limit_in_dollars=request.budget_in_dollars)

    with tempfile.TemporaryDirectory() as directory_name:
        checkout_directory = Path(directory_name)
        write_harness_files(fixture.harness_files, checkout_directory)

        case_files = build_case_files(fixture, request, checkout_directory)
        tools = CaseTools(
            checkout_directory=checkout_directory,
            runner=SilentCommandRunner(),
            created_workflow_paths=frozenset(),
            roles=request.roles,
            budget=budget,
            deadline=create_run_deadline(MonotonicClock(), MAXIMUM_RUN_MINUTES),
        )
        outcomes = await decide_case_files(case_files, tools)

    return summarize_outcomes(fixture.name, case_files, outcomes, budget.spent_in_dollars)
