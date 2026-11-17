from pydantic_ai import RunContext

from antibody.agent.tools.messages import UNKNOWN_HARNESS_FILE_REASON
from antibody.agent.tools.schema import AgentDependencies, HarnessFileContent


def read_harness_file(ctx: RunContext[AgentDependencies], path: str) -> HarnessFileContent:
    """Read an existing harness file by its repository-relative path.

    Args:
        ctx: Run context holding the injected dependencies.
        path: Repository-relative path of the harness file.

    Returns:
        The file content, or a refusal reason when no such harness file exists.
    """
    content = ctx.deps.harness_reader.read_harness_file(path)
    if content is None:
        return HarnessFileContent(
            path=path, content=None, refusal_reason=UNKNOWN_HARNESS_FILE_REASON
        )
    return HarnessFileContent(path=path, content=content, refusal_reason=None)


def list_relevant_harness_paths(ctx: RunContext[AgentDependencies]) -> tuple[str, ...]:
    """List the harness files that touch the paths of the current group.

    Args:
        ctx: Run context holding the injected dependencies.

    Returns:
        Repository-relative paths of the relevant harness files.
    """
    finding_paths = tuple(
        finding.path for finding in ctx.deps.case_file.group.findings if finding.path is not None
    )
    return ctx.deps.harness_reader.list_harness_paths(finding_paths)
