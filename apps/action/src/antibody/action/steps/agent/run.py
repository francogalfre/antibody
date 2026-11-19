from antibody.action.artifact.paths import PATCH_FILE_NAME
from antibody.action.artifact.schema import PatchBundle
from antibody.action.artifact.write import write_artifact
from antibody.action.oidc.schema import HttpTransport
from antibody.action.steps.agent.analysis import analyze_findings
from antibody.action.steps.agent.bundle import build_patch_bundle
from antibody.action.steps.agent.decide import decide_case_files
from antibody.action.steps.agent.inputs import load_agent_inputs
from antibody.action.steps.agent.plan import plan_case_files
from antibody.action.steps.agent.roles import prepare_role_assignments
from antibody.action.steps.agent.schema import AnalysisRequest, BundleInput
from antibody.action.steps.agent.wiring import build_case_tools
from antibody.action.steps.clock import read_current_time
from antibody.action.steps.schema import StepContext
from antibody.agent.budget.schema import SequentialBudget
from antibody.sources.grouping.schema import Embedder


async def run_agent_step(
    context: StepContext, transport: HttpTransport, embedder: Embedder
) -> PatchBundle:
    """Read the findings, run the reader, the engineer and the critic, and write the patches.

    This step holds the model key and no write token.
    """
    inputs = load_agent_inputs(context)
    repository = context.environment.repository

    roles = prepare_role_assignments(context, inputs.configuration, transport)
    budget = SequentialBudget(limit_in_dollars=inputs.configuration.budget_in_dollars_per_run)
    analysis = await analyze_findings(
        AnalysisRequest(inputs, repository, context.now, roles, budget, embedder)
    )

    plan = plan_case_files(context, inputs, analysis)
    tools = build_case_tools(context, inputs, roles, budget)
    outcomes = await decide_case_files(plan.case_files, tools)

    finished_at = read_current_time()
    bundle = build_patch_bundle(
        BundleInput(inputs, repository, context.now, finished_at, plan, analysis, outcomes, budget)
    )
    write_artifact(context.checkout_directory, PATCH_FILE_NAME, bundle)

    return bundle
