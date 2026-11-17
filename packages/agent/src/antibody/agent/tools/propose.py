from pydantic_ai import ModelRetry, RunContext

from antibody.agent.outcome.schema import NoChangeNeeded
from antibody.agent.tools.messages import FORBIDDEN_PATH_REASON, FORBIDDEN_PATHS_RETRY_MESSAGE
from antibody.agent.tools.schema import AgentDependencies, PathVerdict
from antibody.contracts.patch.schema import Patch


def check_path_is_writable(ctx: RunContext[AgentDependencies], path: str) -> PathVerdict:
    """Check whether a path may be written before proposing a change to it.

    Args:
        ctx: Run context holding the injected dependencies.
        path: Repository-relative path you plan to put in the patch.

    Returns:
        Whether the path is writable, and the refusal reason when it is not.
    """
    if ctx.deps.path_policy.is_path_writable(path):
        return PathVerdict(path=path, is_writable=True, refusal_reason=None)
    return PathVerdict(path=path, is_writable=False, refusal_reason=FORBIDDEN_PATH_REASON)


def reject_forbidden_paths(
    ctx: RunContext[AgentDependencies], output: Patch | NoChangeNeeded
) -> Patch | NoChangeNeeded:
    """Send a patch back to the model when any file is outside the allowlist.

    Args:
        ctx: Run context holding the injected dependencies.
        output: The patch or no-change outcome the model produced.

    Returns:
        The output unchanged when every patch path is writable.

    Raises:
        ModelRetry: When at least one patch path is forbidden.
    """
    if isinstance(output, NoChangeNeeded):
        return output
    forbidden_paths = [
        file.path for file in output.files if not ctx.deps.path_policy.is_path_writable(file.path)
    ]
    if forbidden_paths:
        raise ModelRetry(FORBIDDEN_PATHS_RETRY_MESSAGE.format(paths=", ".join(forbidden_paths)))
    return output
