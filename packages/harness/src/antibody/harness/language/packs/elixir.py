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

MIX_MANIFEST = ANYWHERE + r"mix\.exs"

PACK = LanguagePack(
    languages=(Language.ELIXIR,),
    markers=(LanguageMarker(language=Language.ELIXIR, pattern=MIX_MANIFEST),),
    extensions={"ex": Language.ELIXIR, "exs": Language.ELIXIR},
    tools=(
        ToolSpec(
            tool=ToolName.CREDO,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.CREDO_FILE,),
            manifest_hints=(ManifestHint(manifest_pattern=MIX_MANIFEST, text_pattern=r":credo"),),
        ),
    ),
    built_in_categories=frozenset({ToolCategory.FORMATTER, ToolCategory.TEST_RUNNER}),
)
