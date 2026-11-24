IGNORED_INSTRUCTION_REASON = (
    "The instruction already exists and agents ignored it, so another text rule will be ignored "
    "too: use a type, a lint rule, a verification or a hook."
)
MISPLACED_INSTRUCTION_REASON = (
    "The instruction sits in the wrong place: add it as a scoped instruction or skill where the "
    "work happens and delete the far copy."
)
CONFLICTING_INSTRUCTIONS_REASON = (
    "Instructions contradict each other: delete or edit one of them instead of adding more."
)
MISSING_VERIFICATION_REASON = (
    "Agents could not tell their work was wrong: add a verification script or a hook."
)
NEEDS_ENFORCEMENT_REASON = (
    "The problem needs enforcement, not prose: use a type, a lint rule, a verification or a hook."
)
PRODUCT_CODE_REASON = (
    "The cause is product code, which is never written here: decline the change and explain."
)
