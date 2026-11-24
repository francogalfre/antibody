from antibody.contracts.tool.enums import ToolCategory, ToolName
from antibody.harness.allowlist import locations
from antibody.harness.language.schema import LanguagePack, ToolSpec

PACK = LanguagePack(
    is_primary=False,
    tools=(
        ToolSpec(
            tool=ToolName.LEFTHOOK,
            category=ToolCategory.GIT_HOOKS,
            marker_patterns=(locations.LEFTHOOK_FILE,),
        ),
        ToolSpec(
            tool=ToolName.HUSKY,
            category=ToolCategory.GIT_HOOKS,
            marker_patterns=(locations.HUSKY_TREE,),
        ),
        ToolSpec(
            tool=ToolName.PRE_COMMIT,
            category=ToolCategory.GIT_HOOKS,
            marker_patterns=(locations.PRE_COMMIT_FILE,),
        ),
        ToolSpec(
            tool=ToolName.GITHUB_ACTIONS,
            category=ToolCategory.CONTINUOUS_INTEGRATION,
            marker_patterns=(locations.WORKFLOW_FILE,),
        ),
    ),
)
