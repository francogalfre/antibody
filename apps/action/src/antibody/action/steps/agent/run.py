from antibody.action.artifact.paths import PATCH_FILE_NAME
from antibody.action.artifact.schema import PatchBundle
from antibody.action.artifact.write import write_artifact
from antibody.action.oidc.schema import HttpTransport
from antibody.action.overrides.load import load_environment_overrides
from antibody.action.steps.agent.analysis import analyze_findings
from antibody.action.steps.agent.bundle import build_patch_bundle
from antibody.action.steps.agent.decide import decide_case_files
from antibody.action.steps.agent.inputs import load_agent_inputs
from antibody.action.steps.agent.plan import plan_case_files
from antibody.action.steps.agent.schema import AgentServices, AnalysisRequest, BundleInput
from antibody.action.steps.agent.services import build_agent_services
from antibody.action.steps.agent.wiring import build_case_tools
from antibody.action.steps.clock import read_current_time
from antibody.action.steps.schema import StepContext
from antibody.ai.shared.budget.create import create_run_budget
from antibody.ai.shared.budget.log import log_spend_summary
from antibody.ai.shared.clock.create import create_run_deadline
from antibody.ai.shared.clock.monotonic import MonotonicClock
from antibody.sources.grouping.schema import Embedder


async def run_agent_step(
    context: StepContext,
    transport: HttpTransport,
    embedder: Embedder,
    services: AgentServices | None = None,
) -> PatchBundle:
    """Read the findings, run the reader, the engineer and the reviewer, and write the patches.

    This step holds the model key and no write token. Tests pass the services, a run builds them.
    """
    inputs = load_agent_inputs(context)
    deadline = create_run_deadline(MonotonicClock(), inputs.configuration.maximum_run_minutes)
    repository = context.environment.repository

    services = services or build_agent_services(context, inputs.configuration, transport)
    roles = services.roles
    overrides = load_environment_overrides(context.process_environment)
    budget = create_run_budget(
        overrides.budget_in_dollars_per_run or inputs.configuration.budget_in_dollars_per_run
    )
    analysis = await analyze_findings(
        AnalysisRequest(inputs, repository, context.now, roles, budget, embedder)
    )

    plan = plan_case_files(context, inputs, analysis)
    tools = build_case_tools(context, inputs, services, budget, deadline)
    try:
        outcomes = await decide_case_files(plan.case_files, tools)

    finally:
        log_spend_summary(budget)

    finished_at = read_current_time()
    bundle = build_patch_bundle(
        BundleInput(inputs, repository, context.now, finished_at, plan, analysis, outcomes, budget)
    )
    write_artifact(context.checkout_directory, PATCH_FILE_NAME, bundle)

    return bundle
