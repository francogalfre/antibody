from pydantic_ai import ToolOutput

from antibody.ai.engineer.check import run_check
from antibody.ai.engineer.harness import list_harness, write_harness_file
from antibody.ai.engineer.memory import read_memory, update_memory
from antibody.ai.engineer.repository import read_file, read_history, search_code
from antibody.ai.engineer.research.docs import read_library_docs
from antibody.ai.engineer.research.version import lookup_latest_version
from antibody.ai.engineer.submit import decline_changes, submit_changes

ENGINEER_TOOLS = [
    read_memory,
    update_memory,
    list_harness,
    read_file,
    search_code,
    read_history,
    write_harness_file,
    read_library_docs,
    lookup_latest_version,
]
CHECK_TOOLS = [run_check]
ENGINEER_OUTPUTS = [
    ToolOutput(submit_changes, name="submit_changes"),
    ToolOutput(decline_changes, name="decline_changes"),
]
