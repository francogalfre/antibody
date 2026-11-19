from dataclasses import dataclass

from antibody.action.artifact.paths import FINDINGS_FILE_NAME
from antibody.action.artifact.read import read_artifact
from antibody.action.artifact.schema import CollectedFindings
from antibody.action.configuration.load import load_configuration
from antibody.action.steps.schema import StepContext
from antibody.contracts.configuration.schema import AntibodyConfiguration
from antibody.contracts.harness.schema import HarnessFile
from antibody.contracts.memory.schema import MemoryFile
from antibody.contracts.state.schema import StateFile
from antibody.harness.inventory.scan import scan_harness_files
from antibody.memory.file.read import read_memory_file
from antibody.memory.state.read import read_state_file


@dataclass(frozen=True)
class AgentInputs:
    collected: CollectedFindings
    configuration: AntibodyConfiguration
    state: StateFile
    memory: MemoryFile
    harness_files: tuple[HarnessFile, ...]


def load_agent_inputs(context: StepContext) -> AgentInputs:
    """Read everything the agent step needs from the artifact and the checkout."""
    directory = context.checkout_directory

    return AgentInputs(
        collected=read_artifact(directory, FINDINGS_FILE_NAME, CollectedFindings),
        configuration=load_configuration(context.file_system, directory),
        state=read_state_file(context.file_system, directory),
        memory=read_memory_file(context.file_system, directory),
        harness_files=scan_harness_files(directory),
    )
