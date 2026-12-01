from collections.abc import MutableMapping
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from antibody.action.environment.schema import StepEnvironment
from antibody.action.oidc.schema import HttpTransport
from antibody.action.steps.agent.schema import AgentServices
from antibody.ai.memory.storage.schema import TextFileSystem
from antibody.github.client.schema import GitHubClient
from antibody.sources.grouping.schema import Embedder


@dataclass(frozen=True)
class StepContext:
    environment: StepEnvironment
    process_environment: MutableMapping[str, str]
    checkout_directory: Path
    now: datetime
    file_system: TextFileSystem


@dataclass(frozen=True)
class PipelineTools:
    client: GitHubClient
    transport: HttpTransport
    embedder: Embedder
    services: AgentServices | None = None
    publish_client: GitHubClient | None = None
