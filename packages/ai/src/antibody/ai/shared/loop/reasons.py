MODEL_BEHAVIOR_REASON = "The model could not produce a valid result."
FORBIDDEN_PATH_DROP_REASON = "The patch touches a path outside the write allowlist."
TIER_MISMATCH_DROP_REASON = "The patch risk tier does not match the tier of its files."
BUDGET_BEFORE_REVIEW_REASON = "The budget ran out before the review."
MEMORY_EMPTIED_DROP_REASON = (
    "The patch deletes or empties memory sections that have lines. "
    "Edit memory one section at a time and keep what is there."
)
TIME_EXPIRED_REASON = "time limit reached"
TIME_EXPIRED_UNREVIEWED_REASON = (
    "The time limit reached before the review, so the patch was not reviewed."
)
EM_DASH_DROP_REASON = (
    "A proposed file contains an em dash. Use a comma, a colon, parentheses or two sentences."
)
ANTIBODY_DIRECTORY_DROP_REASON = (
    "The patch writes under .antibody/. Only the memory file may change there, "
    "and the pipeline writes the rest."
)
MISSING_REFERENCE_DROP_REASON = (
    "The patch mentions paths that exist neither in the repository nor in the patch: {paths}. "
    "Remove the mention or add the file to the patch."
)
UNREVISABLE_REASONS = frozenset(
    {
        BUDGET_BEFORE_REVIEW_REASON,
        MODEL_BEHAVIOR_REASON,
        TIME_EXPIRED_REASON,
        TIME_EXPIRED_UNREVIEWED_REASON,
    }
)
