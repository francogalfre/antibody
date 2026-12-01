from antibody.ai.reader.agent import interpret_findings
from antibody.ai.reader.schema import ReaderRequest
from antibody.ai.shared.budget.schema import SequentialBudget
from antibody.ai.shared.models.schema import ModelAssignment
from antibody.contracts.finding.schema import Finding
from antibody.sources.interpret.complete import is_interpretation_complete


async def interpret_pending_findings(
    findings: tuple[Finding, ...], reader: ModelAssignment, budget: SequentialBudget
) -> tuple[Finding, ...]:
    """Send the reader only the findings whose parser did not already say the problem.

    Args:
        findings: The findings of the collection window.
        reader: The reader model assignment.
        budget: The run budget.

    Returns:
        The findings in the same order. The model is never called when none is pending.
    """
    pending = tuple(item for item in findings if not is_interpretation_complete(item))

    if not pending:
        return findings

    interpreted = await interpret_findings(
        ReaderRequest(findings=pending, reader=reader, budget=budget)
    )
    by_id = {item.id: item for item in interpreted}

    return tuple(by_id.get(item.id, item) for item in findings)
