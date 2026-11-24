from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import locations
from antibody.harness.language.schema import LanguageMarker, LanguagePack, ToolSpec

PACK = LanguagePack(
    languages=(Language.TYPESCRIPT, Language.JAVASCRIPT),
    markers=(
        LanguageMarker(language=Language.JAVASCRIPT, pattern=locations.ANYWHERE + r"package\.json"),
        LanguageMarker(language=Language.TYPESCRIPT, pattern=locations.TYPESCRIPT_FILE),
    ),
    extensions={
        "ts": Language.TYPESCRIPT,
        "tsx": Language.TYPESCRIPT,
        "mts": Language.TYPESCRIPT,
        "cts": Language.TYPESCRIPT,
        "js": Language.JAVASCRIPT,
        "jsx": Language.JAVASCRIPT,
        "mjs": Language.JAVASCRIPT,
        "cjs": Language.JAVASCRIPT,
    },
    tools=(
        ToolSpec(
            tool=ToolName.ESLINT,
            category=ToolCategory.LINTER,
            marker_patterns=(locations.ESLINT_FILE,),
        ),
        ToolSpec(
            tool=ToolName.BIOME,
            category=ToolCategory.LINTER,
            marker_patterns=(locations.BIOME_FILE,),
        ),
        ToolSpec(
            tool=ToolName.OXLINT,
            category=ToolCategory.LINTER,
            marker_patterns=(locations.OXLINT_FILE,),
        ),
        ToolSpec(
            tool=ToolName.PRETTIER,
            category=ToolCategory.FORMATTER,
            marker_patterns=(locations.PRETTIER_FILE,),
        ),
        ToolSpec(
            tool=ToolName.TYPESCRIPT,
            category=ToolCategory.TYPE_CHECKER,
            marker_patterns=(locations.TYPESCRIPT_FILE,),
        ),
        ToolSpec(
            tool=ToolName.VITEST,
            category=ToolCategory.TEST_RUNNER,
            marker_patterns=(locations.ANYWHERE + r"vitest\.config\.[cm]?[jt]s",),
        ),
        ToolSpec(
            tool=ToolName.JEST,
            category=ToolCategory.TEST_RUNNER,
            marker_patterns=(locations.ANYWHERE + r"jest\.config\.[cm]?[jt]s",),
        ),
        ToolSpec(
            tool=ToolName.DEPENDENCY_CRUISER,
            category=ToolCategory.BOUNDARY_CHECKER,
            marker_patterns=(locations.DEPENDENCY_CRUISER_FILE,),
        ),
        ToolSpec(
            tool=ToolName.ESLINT_PLUGIN_BOUNDARIES,
            category=ToolCategory.BOUNDARY_CHECKER,
        ),
        ToolSpec(
            tool=ToolName.NX,
            category=ToolCategory.BOUNDARY_CHECKER,
            marker_patterns=(locations.ANYWHERE + r"nx\.json",),
        ),
    ),
    strict_languages=frozenset({Language.TYPESCRIPT}),
)
