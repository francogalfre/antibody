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

CARGO_MANIFEST = ANYWHERE + r"Cargo\.toml"

PACK = LanguagePack(
    languages=(Language.RUST,),
    markers=(LanguageMarker(language=Language.RUST, pattern=CARGO_MANIFEST),),
    extensions={"rs": Language.RUST},
    tools=(
        ToolSpec(
            tool=ToolName.CLIPPY,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.CLIPPY_FILE,),
            manifest_hints=(
                ManifestHint(
                    manifest_pattern=CARGO_MANIFEST,
                    text_pattern=r"(?m)^\[(?:workspace\.)?lints[\].]",
                ),
            ),
        ),
        ToolSpec(
            tool=ToolName.RUSTFMT,
            category=ToolCategory.FORMATTER,
            marker_patterns=(configs.RUSTFMT_FILE,),
        ),
        ToolSpec(
            tool=ToolName.CARGO_DENY,
            category=ToolCategory.SECURITY_SCANNER,
            marker_patterns=(configs.CARGO_DENY_FILE,),
        ),
        ToolSpec(
            tool=ToolName.CARGO_TEST,
            category=ToolCategory.TEST_RUNNER,
            marker_patterns=(CARGO_MANIFEST,),
        ),
    ),
    built_in_categories=frozenset({ToolCategory.FORMATTER}),
    boundary_signals=(TextSignal(path_pattern=configs.CARGO_DENY_FILE, text_pattern=r"\[bans"),),
)
