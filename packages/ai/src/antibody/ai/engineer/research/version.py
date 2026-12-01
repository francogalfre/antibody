from pydantic_ai import RunContext

from antibody.ai.engineer.research.docs import refuse
from antibody.ai.engineer.research.enums import Ecosystem
from antibody.ai.engineer.research.messages import (
    INVALID_VERSION_REASON,
    NOT_CONFIGURED_REASON,
    NOTHING_FOUND_REASON,
)
from antibody.ai.engineer.research.schema import ResearchOutcome
from antibody.ai.engineer.research.validate import (
    consume_research_call,
    find_name_refusal,
    is_version_valid,
)
from antibody.ai.engineer.schema import EngineerDependencies
from antibody.ai.shared.safety.block import render_untrusted_block


async def lookup_latest_version(
    run_context: RunContext[EngineerDependencies], ecosystem: Ecosystem, package_name: str
) -> ResearchOutcome:
    """Look up the latest stable version of a dependency in its public registry.

    Use it before writing a rule or a configuration key that depends on a tool version. Only
    dependencies named in the repository manifests can be looked up.

    Args:
        run_context: Run context holding the injected dependencies.
        ecosystem: The registry to ask: npm, pypi, crates, go, maven, rubygems, packagist, nuget.
        package_name: A dependency name from the repository manifests.

    Returns:
        The version inside a quoted block, or the reason nothing was looked up.
    """
    dependencies = run_context.deps
    client = dependencies.registry_client

    if client is None:
        return refuse(NOT_CONFIGURED_REASON)

    refusal = find_name_refusal(dependencies.dependency_names, package_name)

    if refusal is None:
        refusal = consume_research_call(dependencies.research_usage)

    if refusal is not None:
        return refuse(refusal)

    version = await client.fetch_latest_version(ecosystem, package_name)

    if version is None:
        return refuse(NOTHING_FOUND_REASON)

    if not is_version_valid(version):
        return refuse(INVALID_VERSION_REASON)

    return ResearchOutcome(
        block=render_untrusted_block(
            "latest_version", f"{ecosystem.value}:{package_name}", version
        ),
        refusal_reason=None,
    )
