from antibody.action.adapters.catalog import CheckoutHarnessCatalog
from antibody.action.adapters.checker import RefusingCheckRunner
from antibody.action.adapters.memory import RunMemoryStore
from antibody.action.adapters.policy import CheckoutPathPolicy
from antibody.action.adapters.reader import CheckoutRepositoryReader
from antibody.action.adapters.schema import DependenciesRequest
from antibody.ai.engineer.schema import EngineerDependencies
from antibody.contracts.case.schema import CaseFile


def list_comment_bodies(case_file: CaseFile) -> tuple[str, ...]:
    """List the comment texts the engineer must never copy into memory."""
    if case_file.group is None:
        return ()

    return tuple(finding.body for finding in case_file.group.findings)


def build_engineer_dependencies(request: DependenciesRequest) -> EngineerDependencies:
    """Wire every engineer tool Protocol to its real adapter."""
    checkout = request.checkout_directory

    return EngineerDependencies(
        case_file=request.case_file,
        path_policy=CheckoutPathPolicy(checkout, request.created_workflow_paths),
        memory_store=RunMemoryStore(
            request.case_file.memory, list_comment_bodies(request.case_file)
        ),
        harness_catalog=CheckoutHarnessCatalog(checkout),
        repository_reader=CheckoutRepositoryReader(checkout, request.runner),
        check_runner=RefusingCheckRunner(),
        dependency_names=request.dependency_names,
        documentation_client=request.documentation_client,
        registry_client=request.registry_client,
        research_usage=request.research_usage,
    )
