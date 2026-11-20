from antibody.action.artifact.paths import FINDINGS_FILE_NAME
from antibody.action.artifact.read import read_artifact
from antibody.action.artifact.schema import CollectedFindings
from antibody.action.configuration.load import load_configuration
from antibody.action.steps.agent.history import apply_merged_pull_requests, record_rejected_titles
from antibody.action.steps.agent.schema import AgentInputs
from antibody.action.steps.schema import StepContext
from antibody.harness.inventory.scan import scan_harness_files
from antibody.memory.file.read import read_memory_file
from antibody.memory.state.read import read_state_file


def load_agent_inputs(context: StepContext) -> AgentInputs:
    """Read everything the agent step needs from the artifact and the checkout."""
    directory = context.checkout_directory
    collected = read_artifact(directory, FINDINGS_FILE_NAME, CollectedFindings)
    stored_memory = read_memory_file(context.file_system, directory)

    return AgentInputs(
        collected=collected,
        configuration=load_configuration(context.file_system, directory),
        state=apply_merged_pull_requests(
            read_state_file(context.file_system, directory), collected.merged_pull_requests
        ),
        memory=record_rejected_titles(stored_memory, collected.rejected_pull_request_titles),
        stored_memory=stored_memory,
        harness_files=scan_harness_files(directory),
    )
