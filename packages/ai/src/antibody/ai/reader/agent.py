import structlog
from pydantic_ai import Agent

from antibody.ai.reader.limits import FINDINGS_PER_CALL_MAX_COUNT, READER_OUTPUT_RETRIES
from antibody.ai.reader.paths import PROMPT_PATH
from antibody.ai.reader.schema import ReaderDependencies, ReaderOutput, ReaderRequest
from antibody.ai.reader.validate import require_one_label_per_finding
from antibody.ai.shared.budget.call import run_with_budget
from antibody.ai.shared.budget.exceptions import ModelBehaviorError
from antibody.ai.shared.budget.schema import BudgetedCall
from antibody.ai.shared.models.enums import AgentRole
from antibody.ai.shared.safety.finding import render_finding
from antibody.contracts.finding.schema import Finding

logger = structlog.get_logger()


def build_reader(request: ReaderRequest) -> Agent[ReaderDependencies, ReaderOutput]:
    """Create the reader agent. It has no tools and returns labels only.

    Args:
        request: The reader model assignment.

    Returns:
        An agent that returns one label per finding.
    """
    agent = Agent(
        request.reader.model,
        deps_type=ReaderDependencies,
        output_type=ReaderOutput,
        instructions=PROMPT_PATH.read_text(encoding="utf-8"),
        model_settings=request.reader.model_settings,
        retries={"output": READER_OUTPUT_RETRIES},
        name="antibody_reader",
    )

    agent.output_validator(require_one_label_per_finding)

    return agent


def apply_labels(batch: tuple[Finding, ...], output: ReaderOutput) -> tuple[Finding, ...]:
    """Set the interpretation of each finding from its label.

    Args:
        batch: The findings sent to the reader.
        output: The labels the reader returned.

    Returns:
        The same findings in the same order, with interpretation set.
    """
    interpretations = {label.finding_id: label.interpretation for label in output.labels}

    return tuple(
        finding.model_copy(update={"interpretation": interpretations[finding.id]})
        for finding in batch
    )


async def interpret_batch(
    request: ReaderRequest, batch: tuple[Finding, ...]
) -> tuple[Finding, ...]:
    """Label one batch of findings with a single model call.

    Args:
        request: The reader model assignment and the run budget.
        batch: At most the batch cap of findings.

    Returns:
        The findings with interpretation set, or unchanged when the model fails.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during the call.
    """
    call = BudgetedCall(
        role=AgentRole.READER,
        prompt="\n".join(render_finding(finding) for finding in batch),
        prices=request.reader.prices,
        budget=request.budget,
        dependencies=ReaderDependencies(finding_ids=tuple(finding.id for finding in batch)),
    )

    try:
        run = await run_with_budget(build_reader(request), call)

    except ModelBehaviorError:
        logger.warning("reader.batch_left_unlabeled", finding_count=len(batch))
        return batch

    return apply_labels(batch, run.output)


async def interpret_findings(request: ReaderRequest) -> tuple[Finding, ...]:
    """Label every finding without ever dropping one.

    Args:
        request: The findings, the reader model assignment and the run budget.

    Returns:
        The same findings in the same order, with interpretation set where the reader answered.

    Raises:
        BudgetExhaustedError: When the budget is gone before or during a call.
    """
    interpreted: list[Finding] = []

    for start in range(0, len(request.findings), FINDINGS_PER_CALL_MAX_COUNT):
        batch = request.findings[start : start + FINDINGS_PER_CALL_MAX_COUNT]
        interpreted.extend(await interpret_batch(request, batch))

    return tuple(interpreted)
