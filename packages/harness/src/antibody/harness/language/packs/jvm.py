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

BUILD_FILE = ANYWHERE + r"(?:pom\.xml|build\.gradle(?:\.kts)?|libs\.versions\.toml)"


def _hint(text_pattern: str) -> ManifestHint:
    return ManifestHint(manifest_pattern=BUILD_FILE, text_pattern=r"(?i)" + text_pattern)


PACK = LanguagePack(
    languages=(Language.JAVA, Language.KOTLIN),
    markers=(
        LanguageMarker(language=Language.JAVA, pattern=ANYWHERE + r"pom\.xml"),
        LanguageMarker(language=Language.JAVA, pattern=ANYWHERE + r"build\.gradle"),
        LanguageMarker(language=Language.KOTLIN, pattern=ANYWHERE + r"build\.gradle\.kts"),
    ),
    extensions={"java": Language.JAVA, "kt": Language.KOTLIN, "kts": Language.KOTLIN},
    tools=(
        ToolSpec(
            tool=ToolName.CHECKSTYLE,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.CHECKSTYLE_FILE,),
            manifest_hints=(_hint("checkstyle"),),
        ),
        ToolSpec(
            tool=ToolName.PMD,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.PMD_FILE,),
            manifest_hints=(_hint(r"\bpmd\b"),),
        ),
        ToolSpec(
            tool=ToolName.SPOTBUGS,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.SPOTBUGS_FILE,),
            manifest_hints=(_hint("spotbugs"),),
        ),
        ToolSpec(
            tool=ToolName.DETEKT,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.DETEKT_FILE,),
            manifest_hints=(_hint("detekt"),),
        ),
        ToolSpec(
            tool=ToolName.KTLINT,
            category=ToolCategory.FORMATTER,
            manifest_hints=(_hint("ktlint"),),
        ),
        ToolSpec(
            tool=ToolName.ARCHUNIT,
            category=ToolCategory.BOUNDARY_CHECKER,
            manifest_hints=(_hint("archunit"),),
        ),
        ToolSpec(
            tool=ToolName.JUNIT,
            category=ToolCategory.TEST_RUNNER,
            manifest_hints=(_hint("junit"),),
        ),
    ),
    boundary_signals=(
        TextSignal(path_pattern=configs.CHECKSTYLE_FILE, text_pattern=r"ImportControl"),
        TextSignal(path_pattern=configs.DETEKT_FILE, text_pattern=r"ForbiddenImport"),
    ),
)
