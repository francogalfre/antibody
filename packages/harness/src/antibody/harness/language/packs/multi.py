from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import configs
from antibody.harness.allowlist.locations import ANYWHERE
from antibody.harness.language.schema import (
    LanguagePack,
    ManifestHint,
    ToolSpec,
)

PACK = LanguagePack(
    is_primary=False,
    tools=(
        ToolSpec(
            tool=ToolName.SEMGREP,
            category=ToolCategory.STRUCTURAL_SEARCH,
            marker_patterns=(
                ANYWHERE + r"\.semgrep\.ya?ml",
                ANYWHERE + r"semgrep\.ya?ml",
                ANYWHERE + r"\.semgrep/.+",
            ),
            manifest_hints=(
                ManifestHint(
                    manifest_pattern=ANYWHERE + r"\.pre-commit-config\.ya?ml",
                    text_pattern=r"semgrep",
                ),
            ),
        ),
        ToolSpec(
            tool=ToolName.AST_GREP,
            category=ToolCategory.STRUCTURAL_SEARCH,
            marker_patterns=(ANYWHERE + r"sgconfig\.ya?ml", ANYWHERE + r"\.ast-grep/.+"),
        ),
        ToolSpec(
            tool=ToolName.EDITORCONFIG,
            category=ToolCategory.FORMATTER,
            marker_patterns=(configs.EDITORCONFIG_FILE,),
        ),
    ),
)
