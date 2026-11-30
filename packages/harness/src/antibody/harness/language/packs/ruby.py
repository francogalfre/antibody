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

GEMFILE = ANYWHERE + r"Gemfile"

PACK = LanguagePack(
    languages=(Language.RUBY,),
    markers=(LanguageMarker(language=Language.RUBY, pattern=GEMFILE),),
    extensions={"rb": Language.RUBY},
    tools=(
        ToolSpec(
            tool=ToolName.RUBOCOP,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.RUBOCOP_FILE,),
            manifest_hints=(ManifestHint(manifest_pattern=GEMFILE, text_pattern=r"rubocop"),),
        ),
        ToolSpec(
            tool=ToolName.SORBET,
            category=ToolCategory.TYPE_CHECKER,
            marker_patterns=(configs.SORBET_FILE,),
            manifest_hints=(ManifestHint(manifest_pattern=GEMFILE, text_pattern=r"sorbet"),),
        ),
        ToolSpec(
            tool=ToolName.PACKWERK,
            category=ToolCategory.BOUNDARY_CHECKER,
            marker_patterns=(configs.PACKWERK_FILE,),
            manifest_hints=(ManifestHint(manifest_pattern=GEMFILE, text_pattern=r"packwerk"),),
        ),
        ToolSpec(
            tool=ToolName.RSPEC,
            category=ToolCategory.TEST_RUNNER,
            marker_patterns=(ANYWHERE + r"\.rspec",),
            manifest_hints=(ManifestHint(manifest_pattern=GEMFILE, text_pattern=r"rspec"),),
        ),
    ),
)
