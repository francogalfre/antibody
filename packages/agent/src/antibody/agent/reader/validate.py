from pydantic_ai import ModelRetry, RunContext

from antibody.agent.reader.messages import LABEL_MISMATCH_MESSAGE
from antibody.agent.reader.schema import ReaderDependencies, ReaderOutput


def require_one_label_per_finding(
    run_context: RunContext[ReaderDependencies], output: ReaderOutput
) -> ReaderOutput:
    """Send the labels back when a finding is missing, repeated or invented.

    Args:
        run_context: Run context holding the ids of the findings in this call.
        output: The labels the model produced.

    Returns:
        The output unchanged when every finding has exactly one label.

    Raises:
        ModelRetry: When the labels do not match the findings one to one.
    """
    expected_ids = list(run_context.deps.finding_ids)
    returned_ids = [label.finding_id for label in output.labels]

    if sorted(returned_ids) == sorted(expected_ids):
        return output

    missing = [finding_id for finding_id in expected_ids if finding_id not in returned_ids]
    unexpected = [finding_id for finding_id in returned_ids if finding_id not in expected_ids]

    raise ModelRetry(LABEL_MISMATCH_MESSAGE.format(missing=missing, unexpected=unexpected))
