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
TOO_MANY_TOOL_CALLS_MESSAGE = (
    "This response asked for {requested} tool calls. A response may ask for at most {maximum}. "
    "Send fewer calls in the next response."
)
UNKNOWN_EVIDENCE_MESSAGE = "These cite evidence that is not in the case file: {unknown}."
INVALID_PATCH_MESSAGE = "The patch is not valid: {details}"
MEMORY_WHOLE_WRITE_REASON = (
    "The memory file is never written whole. Use update_memory to edit one section at a time."
)
EMPTY_QUERY_REASON = "The query is empty."
ALREADY_STAGED_REASON = (
    "This path is already staged in this pass. Do not write it again: "
    "submit the changes, or decline."
)
MEMORY_UPDATES_EXHAUSTED_REASON = (
    "The memory was updated as often as one pass allows. Do not call update_memory again: "
    "submit the changes."
)
CHECK_ALREADY_ASKED_REASON = (
    "A check was already asked for in this pass. Do not call run_check again: "
    "say in the summary that the change was not checked."
)
ALREADY_READ_REASON = "This file was already read in this pass. See the earlier reply."
THIN_SUMMARY_MESSAGE = (
    "The summary must be a plain paragraph of {minimum} to {maximum} characters that says what "
    "kept going wrong and what the change does, for a reader who has not seen the audit."
)
MISSING_ALTERNATIVES_MESSAGE = (
    "The reasoning must name at least one rejected alternative as a line starting with "
    "`- ` in the form `- <option>: <why not>`."
)
LONG_FILE_REASON_MESSAGE = (
    "The reason of every file must be one line of at most {maximum} characters. "
    "Too long or multi-line: {paths}."
)
NO_OP_REASON = "This content is identical to the current file. Change something or do not write it."
WHOLE_REWRITE_REASON = (
    "This rewrites most of an existing file. Keep the lines that stay and change only the "
    "section the fix needs."
)
WRITABLE_SUGGESTION_TEXT = (
    " Writable files in this repository: {paths}. Pick one of them, or decline_changes "
    "and say in the reason why no writable file can fix it. Never create a substitute file."
)
NO_WRITABLE_SUGGESTION_TEXT = (
    " No existing harness file is writable here. Decline with decline_changes and say why, "
    "or list the problem in not_fixed. Never create a substitute file."
)
SEED_HEADING = (
    "Current content of the harness files closest to this problem. You do not need to read "
    "them again. Read at most 3 other files, then write and submit:"
)
ALLOWLIST_TEXT = "\n".join(
    [
        (
            "Where you may write:\n"
            "- standard: AGENTS.md, CLAUDE.md, .claude/rules/, .claude/skills/, .cursor/rules/, "
            "lint, format and type configuration files, reviewer bot configuration."
        ),
        (
            "- sensitive (its own patch): git hooks, agent hook files, scripts/check.* and "
            "scripts/verify.*, CI workflow files Antibody created."
        ),
        (
            "- never: manifests such as package.json and pyproject.toml, product code, tests, "
            "lockfiles, dependencies, secrets."
        ),
        (
            "When the right target is not writable, do not invent a substitute file: decline, "
            "or list it in not_fixed."
        ),
    ]
)
INVALID_FILE_ARGUMENTS_MESSAGE = (
    "This file change is not valid: {details}. Send path (relative to the repository root), "
    "action (create, replace or delete), content (the full new text of the file, left out only "
    "for delete) and reason (one line). Nothing was staged: call write_harness_file again with "
    "the arguments fixed."
)
MISSING_FILE_REASON = (
    "Cannot {action} {path}: no file exists there in the checkout. Use action create to add "
    "a new file, or leave the path alone. Never delete or replace a file you have not read."
)
ESCAPED_CONTENT_MESSAGE = (
    "content looks like a quoted or JSON-escaped string (a stray leading quote, or literal "
    "backslash-n instead of line breaks). Send the file text itself: real line breaks and no "
    "surrounding quotes"
)
