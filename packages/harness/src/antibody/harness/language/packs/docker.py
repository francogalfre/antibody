from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import configs
from antibody.harness.language.schema import (
    LanguagePack,
    ToolSpec,
)

PACK = LanguagePack(
    is_primary=False,
    tools=(
        ToolSpec(
            tool=ToolName.HADOLINT,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.HADOLINT_FILE,),
        ),
    ),
)
