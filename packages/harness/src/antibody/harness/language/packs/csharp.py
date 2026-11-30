from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import configs
from antibody.harness.allowlist.locations import ANYWHERE
from antibody.harness.language.schema import (
    LanguageMarker,
    LanguagePack,
    ManifestHint,
    TextSignal,
    ToolSpec,
)

PROJECT_FILE = ANYWHERE + r"(?:Directory\.Build\.props|[^/]*\.csproj)"
ANALYZER_PATTERN = (
    r"Microsoft\.CodeAnalysis\.|StyleCop|Roslynator|<AnalysisLevel>|<AnalysisMode>"
    r"|<EnableNETAnalyzers>"
)

PACK = LanguagePack(
    languages=(Language.CSHARP,),
    markers=(
        LanguageMarker(language=Language.CSHARP, pattern=ANYWHERE + r"[^/]*\.csproj"),
        LanguageMarker(language=Language.CSHARP, pattern=ANYWHERE + r"global\.json"),
        LanguageMarker(language=Language.CSHARP, pattern=configs.DIRECTORY_BUILD_FILE),
    ),
    extensions={"cs": Language.CSHARP},
    tools=(
        ToolSpec(
            tool=ToolName.DOTNET_ANALYZERS,
            category=ToolCategory.LINTER,
            manifest_hints=(
                ManifestHint(manifest_pattern=PROJECT_FILE, text_pattern=ANALYZER_PATTERN),
            ),
        ),
    ),
    built_in_categories=frozenset({ToolCategory.FORMATTER, ToolCategory.TEST_RUNNER}),
    strict_languages=frozenset({Language.CSHARP}),
    strictness_signals=(
        TextSignal(path_pattern=PROJECT_FILE, text_pattern=r"<Nullable>\s*enable"),
        TextSignal(path_pattern=PROJECT_FILE, text_pattern=r"<TreatWarningsAsErrors>\s*true"),
    ),
)
