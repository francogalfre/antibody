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

GO_MODULE = ANYWHERE + r"go\.mod"

PACK = LanguagePack(
    languages=(Language.GO,),
    markers=(LanguageMarker(language=Language.GO, pattern=GO_MODULE),),
    extensions={"go": Language.GO},
    tools=(
        ToolSpec(
            tool=ToolName.GOLANGCI_LINT,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.GOLANGCI_FILE,),
        ),
        ToolSpec(
            tool=ToolName.STATICCHECK,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.STATICCHECK_FILE,),
            manifest_hints=(
                ManifestHint(
                    manifest_pattern=configs.GOLANGCI_FILE, text_pattern=r"\bstaticcheck\b"
                ),
            ),
        ),
        ToolSpec(
            tool=ToolName.GO_VET,
            category=ToolCategory.LINTER,
            manifest_hints=(
                ManifestHint(manifest_pattern=configs.GOLANGCI_FILE, text_pattern=r"\bgovet\b"),
            ),
        ),
        ToolSpec(
            tool=ToolName.GOFMT,
            category=ToolCategory.FORMATTER,
            manifest_hints=(
                ManifestHint(
                    manifest_pattern=configs.GOLANGCI_FILE,
                    text_pattern=r"\bgofumpt\b|\bgofmt\b",
                ),
            ),
        ),
        ToolSpec(
            tool=ToolName.GO_TEST,
            category=ToolCategory.TEST_RUNNER,
            marker_patterns=(GO_MODULE,),
        ),
    ),
    built_in_categories=frozenset({ToolCategory.FORMATTER}),
    boundary_signals=(TextSignal(path_pattern=configs.GOLANGCI_FILE, text_pattern=r"depguard"),),
)
