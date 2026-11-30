from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import configs
from antibody.harness.allowlist.locations import ANYWHERE
from antibody.harness.language.schema import (
    LanguageMarker,
    LanguagePack,
    TextSignal,
    ToolSpec,
)

PACK = LanguagePack(
    languages=(Language.DART,),
    markers=(LanguageMarker(language=Language.DART, pattern=ANYWHERE + r"pubspec\.ya?ml"),),
    extensions={"dart": Language.DART},
    tools=(
        ToolSpec(
            tool=ToolName.DART_ANALYZER,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.DART_ANALYSIS_FILE,),
        ),
    ),
    built_in_categories=frozenset({ToolCategory.FORMATTER, ToolCategory.TEST_RUNNER}),
    strict_languages=frozenset({Language.DART}),
    strictness_signals=(
        TextSignal(
            path_pattern=configs.DART_ANALYSIS_FILE,
            text_pattern=r"strict-(?:casts|inference|raw-types):\s*true",
        ),
    ),
)
