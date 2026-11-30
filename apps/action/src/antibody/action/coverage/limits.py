from antibody.contracts.harness.enums import HarnessFileKind

MINIMUM_SIMILARITY = 0.68
MAXIMUM_COVERAGES_PER_GROUP = 3
MAXIMUM_CHUNKS = 300
MINIMUM_CHUNK_CHARACTERS = 20
MAXIMUM_CHUNK_CHARACTERS = 500
CHUNK_SEPARATOR = "\n\n"
ENFORCED_KINDS = frozenset(
    {
        HarnessFileKind.LINT_CONFIGURATION,
        HarnessFileKind.FORMAT_CONFIGURATION,
        HarnessFileKind.TYPE_CONFIGURATION,
        HarnessFileKind.BOUNDARY_CONFIGURATION,
        HarnessFileKind.CHECK_SCRIPT,
        HarnessFileKind.GIT_HOOK,
        HarnessFileKind.AGENT_HOOK,
        HarnessFileKind.CI_WORKFLOW,
    }
)
