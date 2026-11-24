UNKNOWN_FILE_REASON = "No readable file exists at this path inside the checkout."
NEVER_TIER_REASON = (
    "This path is never writable. Choose a harness file, "
    "or decline when no allowed file can fix it."
)
REPORT_ONLY_REASON = (
    "This path is report only. It is recorded as a note for the pull request and never written."
)
TIER_CONFLICT_REASON = (
    "A patch holds one risk tier. Sensitive changes are their own patch: "
    "submit this patch and leave the other tier for a later run."
)
PATCH_FULL_REASON = "The patch reached its limit of files or lines. What does not fit waits."
INVALID_CHANGE_REASON = "The change is not valid: {details}"
REPORT_ONLY_NOTE = "{path}: {reason}"
NOTHING_STAGED_MESSAGE = "Nothing is staged. Stage files with write_harness_file or decline."
UNKNOWN_EVIDENCE_MESSAGE = "These cite evidence that is not in the case file: {unknown}."
INVALID_PATCH_MESSAGE = "The patch is not valid: {details}"
MEMORY_WHOLE_WRITE_REASON = (
    "The memory file is never written whole. Use update_memory to edit one section at a time."
)
EMPTY_QUERY_REASON = "The query is empty."
