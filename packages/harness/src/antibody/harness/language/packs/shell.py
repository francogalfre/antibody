from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import configs
from antibody.harness.language.schema import (
    LanguagePack,
    ToolSpec,
)

PACK = LanguagePack(
    languages=(Language.SHELL,),
    is_primary=False,
    extensions={"sh": Language.SHELL, "bash": Language.SHELL},
    tools=(
        ToolSpec(
            tool=ToolName.SHELLCHECK,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.SHELLCHECK_FILE,),
        ),
    ),
)
