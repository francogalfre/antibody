import os

from antibody.action.environment.load import load_step_environment
from antibody.action.steps.clock import read_current_time
from antibody.action.steps.schema import StepContext
from antibody.ai.memory.storage.local import LocalTextFileSystem


def build_step_context() -> StepContext:
    """Build the context of a step from the process environment and the working directory."""
    environment = load_step_environment(os.environ)

    return StepContext(
        environment=environment,
        process_environment=os.environ,
        checkout_directory=environment.workspace_directory.resolve(),
        now=read_current_time(),
        file_system=LocalTextFileSystem(),
    )
