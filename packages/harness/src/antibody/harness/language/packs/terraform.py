from antibody.contracts.language.enums import Language
from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import configs
from antibody.harness.language.schema import (
    LanguagePack,
    ToolSpec,
)

PACK = LanguagePack(
    languages=(Language.TERRAFORM,),
    is_primary=False,
    extensions={"tf": Language.TERRAFORM},
    tools=(
        ToolSpec(
            tool=ToolName.TFLINT,
            category=ToolCategory.LINTER,
            marker_patterns=(configs.TFLINT_FILE,),
        ),
    ),
)
