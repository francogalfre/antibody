from dataclasses import dataclass, field
from pathlib import Path

from antibody.ai.engineer.research.schema import DocumentationClient, RegistryClient, ResearchUsage
from antibody.contracts.case.schema import CaseFile
from antibody.trial.command.schema import CommandRunner


@dataclass(frozen=True)
class DependenciesRequest:
    case_file: CaseFile
    checkout_directory: Path
    runner: CommandRunner
    created_workflow_paths: frozenset[str]
    dependency_names: frozenset[str] = frozenset()
    documentation_client: DocumentationClient | None = None
    registry_client: RegistryClient | None = None
    research_usage: ResearchUsage = field(default_factory=ResearchUsage)
