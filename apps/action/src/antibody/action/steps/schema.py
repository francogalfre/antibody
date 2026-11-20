from collections.abc import MutableMapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from antibody.action.environment.schema import StepEnvironment
from antibody.memory.storage.schema import TextFileSystem


@dataclass(frozen=True)
class StepContext:
    environment: StepEnvironment
    process_environment: MutableMapping[str, str]
    checkout_directory: Path
    now: datetime
    file_system: TextFileSystem
