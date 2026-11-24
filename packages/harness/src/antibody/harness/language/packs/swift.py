from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import configs
from antibody.harness.allowlist.locations import ANYWHERE
from antibody.harness.language.schema import (
    LanguageMarker,
    LanguagePack,
    ManifestHint,
    ToolSpec,
)

PACKAGE_MANIFEST = ANYWHERE + r"Package\.swift"

PACK = LanguagePack(
    languages=(Language.SWIFT,),
    markers=(LanguageMarker(language=Language.SWIFT, pattern=PACKAGE_MANIFEST),),
    extensions={"swift": Language.SWIFT},
    tools=(
        ToolSpec(
            tool=ToolName.SWIFTLINT,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.SWIFTLINT_FILE,),
            manifest_hints=(
                ManifestHint(manifest_pattern=PACKAGE_MANIFEST, text_pattern=r"(?i)swiftlint"),
            ),
        ),
    ),
    built_in_categories=frozenset({ToolCategory.FORMATTER, ToolCategory.TEST_RUNNER}),
)
