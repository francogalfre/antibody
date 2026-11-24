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

COMPOSER_MANIFEST = ANYWHERE + r"composer\.json"


def _hint(text_pattern: str) -> ManifestHint:
    return ManifestHint(manifest_pattern=COMPOSER_MANIFEST, text_pattern=text_pattern)


PACK = LanguagePack(
    languages=(Language.PHP,),
    markers=(LanguageMarker(language=Language.PHP, pattern=COMPOSER_MANIFEST),),
    extensions={"php": Language.PHP},
    tools=(
        ToolSpec(
            tool=ToolName.PHPSTAN,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.PHPSTAN_FILE,),
            manifest_hints=(_hint(r"phpstan/phpstan"),),
        ),
        ToolSpec(
            tool=ToolName.PSALM,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.PSALM_FILE,),
            manifest_hints=(_hint(r"vimeo/psalm"),),
        ),
        ToolSpec(
            tool=ToolName.PHP_CS_FIXER,
            category=ToolCategory.FORMATTER,
            marker_patterns=(configs.PHP_CS_FIXER_FILE,),
            manifest_hints=(_hint(r"php-cs-fixer"),),
        ),
        ToolSpec(
            tool=ToolName.DEPTRAC,
            category=ToolCategory.BOUNDARY_CHECKER,
            marker_patterns=(configs.DEPTRAC_FILE,),
            manifest_hints=(_hint(r"deptrac"),),
        ),
        ToolSpec(
            tool=ToolName.PHPUNIT,
            category=ToolCategory.TEST_RUNNER,
            marker_patterns=(ANYWHERE + r"phpunit\.xml(?:\.dist)?",),
            manifest_hints=(_hint(r"phpunit/phpunit"),),
        ),
    ),
    strict_languages=frozenset({Language.PHP}),
    strictness_signals=(
        TextSignal(path_pattern=configs.PHPSTAN_FILE, text_pattern=r"level:\s*(?:[6-9]|10|max)\b"),
        TextSignal(path_pattern=configs.PSALM_FILE, text_pattern=r'errorLevel="[1-3]"'),
    ),
)
