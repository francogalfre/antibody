from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import configs
from antibody.harness.language.schema import (
    LanguagePack,
    ToolSpec,
)

PACK = LanguagePack(
    languages=(Language.SQL,),
    is_primary=False,
    extensions={"sql": Language.SQL},
    tools=(
        ToolSpec(
            tool=ToolName.SQLFLUFF,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.SQLFLUFF_FILE,),
        ),
    ),
)
