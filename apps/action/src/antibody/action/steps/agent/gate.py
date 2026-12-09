import structlog

from antibody.action.oidc.gate import fetch_run_gate
from antibody.action.oidc.schema import HttpTransport
from antibody.action.output.write import write_step_output
from antibody.action.steps.schema import StepContext

logger = structlog.get_logger()

SHOULD_RUN_OUTPUT = "should_run"


def should_run_agent_step(context: StepContext, transport: HttpTransport) -> bool:
    """Ask the API whether this run should happen and publish the answer as a step output.

    Args:
        context: The step context.
        transport: Sends the OIDC and gate requests.

    Returns:
        False when the repository is inactive or the saved schedule skips this tick. True when no
        API url is configured.
    """
    gate = fetch_run_gate(context.environment, transport)
    should_run = gate is None or gate.should_run

    write_step_output(context.environment.output_path, SHOULD_RUN_OUTPUT, str(should_run).lower())

    if not should_run and gate is not None:
        logger.info(
            "agent.run_skipped", reason=gate.reason, repository=context.environment.repository
        )

    return should_run
