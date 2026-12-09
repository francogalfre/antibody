PATCH_MAXIMUM_LINES = 800
BRANCH_PREFIX = "antibody/"
BRANCH_SLUG_MAX_LENGTH = 40
VACCINE_BRANCH_SLUG = "initial-vaccine"
UPKEEP_BRANCH_SLUG = "harness-upkeep"
SENSITIVE_BRANCH_SUFFIX = "-sensitive"
MEMORY_FILE_PATH = ".antibody/memory.md"
COMMIT_MESSAGE_PREFIX = "chore(antibody): "
COMMIT_MESSAGE_MAX_LENGTH = 72
TIER_MISMATCH_REASON = (
    "A pull request holds one risk tier and every path must have the tier the patch claims."
)
TOO_LARGE_REASON = "The patch writes more lines than one pull request may carry."

FEEDBACK_PATH = "/feedback"
